function validate_state_space_mimo()
% TATTO-04: Independent Cross-Validation Engine (Core MATLAB, Zero Toolboxes)
% ---------------------------------------------------------------------------
% Reads shared plant matrices, gains (K, L, N), initial conditions, and
% reference Python trajectories from simulations/python/results_metrics.json.
% Verifies Kalman, PBH, Van Loan finite Gramians, Kronecker Lyapunov infinite
% Gramians, Rosenbrock prefilter N (D ~= 0), separation principle spectrum,
% feedthrough cancellation, and ode45 trajectory match (max_abs_diff < 1e-6).
%
% Outputs: simulations/matlab/results_metrics_matlab.json

    scriptDir = fileparts(mfilename('fullpath'));
    projectRoot = fileparts(fileparts(scriptDir));
    pyJsonPath = fullfile(projectRoot, 'simulations', 'python', 'results_metrics.json');
    mlJsonPath = fullfile(scriptDir, 'results_metrics_matlab.json');

    assert(isfile(pyJsonPath), 'Missing Python metrics JSON: %s', pyJsonPath);
    pyData = jsondecode(fileread(pyJsonPath));

    out = struct();
    out.metadata = struct( ...
        'project', 'TATTO-04', ...
        'engine', sprintf('MATLAB %s (core ode45/expm/eig/rank/kron)', version), ...
        'ode_method', 'ode45 (RelTol=1e-10, AbsTol=1e-12)', ...
        'cross_val_threshold', 1e-6 ...
    );
    out.plants = struct();

    plantNames = fieldnames(pyData.plants);
    allPassed = true;

    for i = 1:numel(plantNames)
        pname = plantNames{i};
        pl = pyData.plants.(pname);

        n = pl.structural.dims.n;
        m = pl.structural.dims.m;
        p = pl.structural.dims.p;

        A = toMatrix(pl.matrices.A, n, n);
        B = toMatrix(pl.matrices.B, n, m);
        C = toMatrix(pl.matrices.C, p, n);
        D = toMatrix(pl.matrices.D, p, m);

        eigsOL = eig(A);
        isHurwitz = all(real(eigsOL) < -1e-12);

        % Kalman controllability and observability matrices
        Cmat = zeros(n, n * m);
        Omat = zeros(n * p, n);
        Apow = eye(n);
        for k = 0:(n - 1)
            Cmat(:, k*m + (1:m)) = Apow * B;
            Omat(k*p + (1:p), :) = C * Apow;
            Apow = Apow * A;
        end
        rankC = rank(Cmat);
        rankO = rank(Omat);

        % PBH modal rank test
        uniqEigs = clusterEigs(eigsOL, 1e-6);
        isStab = true;
        isDet = true;
        pbhPassC = true;
        pbhPassO = true;
        for q = 1:numel(uniqEigs)
            lam = uniqEigs(q);
            rc = rank([lam * eye(n) - A, B], 1e-9);
            ro = rank([lam * eye(n) - A; C], 1e-9);
            if rc < n
                pbhPassC = false;
                if real(lam) >= -1e-12
                    isStab = false;
                end
            end
            if ro < n
                pbhPassO = false;
                if real(lam) >= -1e-12
                    isDet = false;
                end
            end
        end

        % Finite-horizon Gramians via Van Loan block matrix exponential
        Tgram = pl.structural.gramian_finite.horizon_T;
        WcFin = vanLoanGram(A, B, Tgram);
        WoFin = vanLoanGram(A.', C.', Tgram);
        wcFinEigs = sort(real(eig(WcFin)));
        woFinEigs = sort(real(eig(WoFin)));
        wcPyEigs = sort(pl.structural.gramian_finite.wc_eigs(:));
        gramFinDiff = max(abs(wcFinEigs - wcPyEigs));

        % Infinite-horizon Gramians via exact Kronecker Lyapunov solver (core MATLAB)
        gramInf = struct();
        if isHurwitz
            WcInf = lyapKron(A, B * B.');
            WoInf = lyapKron(A.', C.' * C);
            resC = norm(A * WcInf + WcInf * A.' + B * B.', 'fro');
            resO = norm(A.' * WoInf + WoInf * A + C.' * C, 'fro');
            gramInf.exists = true;
            gramInf.wc_min_eig = min(real(eig(WcInf)));
            gramInf.wo_min_eig = min(real(eig(WoInf)));
            gramInf.lyap_res_c = resC;
            gramInf.lyap_res_o = resO;
        else
            gramInf.exists = false;
            gramInf.reason = 'Matrix A is not strictly Hurwitz (contains eigenvalue with Re(lambda) >= -1e-12).';
        end

        pRes = struct();
        pRes.dims = struct('n', n, 'm', m, 'p', p);
        pRes.kalman_rank_C = rankC;
        pRes.kalman_rank_O = rankO;
        pRes.controllable = (rankC == n) && pbhPassC;
        pRes.observable = (rankO == n) && pbhPassO;
        pRes.stabilizable = isStab;
        pRes.detectable = isDet;
        pRes.is_hurwitz = isHurwitz;
        pRes.gramian_finite_wc_eigs = wcFinEigs.';
        pRes.gramian_finite_wc_py_diff = gramFinDiff;
        pRes.gramian_infinite = gramInf;

        if isfield(pl, 'simulation')
            K = toMatrix(pl.gains.K, m, n);
            L = toMatrix(pl.gains.L, n, p);
            N = toMatrix(pl.gains.N, m, p);
            rVec = pl.ic.r(:);
            x0 = pl.ic.x0(:);
            xh0 = pl.ic.xhat0(:);

            % Verify prefilter N independently via Rosenbrock P(0)
            P0 = [A, B; C, D];
            solN = P0 \ [zeros(n, p); eye(p)];
            Nx = solN(1:n, :);
            Nu = solN(n+1:end, :);
            Ncheck = Nu + K * Nx;
            prefilterDiff = norm(Ncheck - N, 'fro');

            % Verify separation principle spectrum
            Aaug = [A - B*K, B*K; zeros(n, n), A - L*C];
            eigsUnion = [eig(A - B*K); eig(A - L*C)];
            sepSpecErr = spectralHausdorff(eig(Aaug), eigsUnion);

            % Integrate full closed-loop plant + Luenberger observer with ode45
            tGrid = pl.simulation.trajectories.t(:);
            opts = odeset('RelTol', 1e-10, 'AbsTol', 1e-12);
            odeFn = @(t, z) closedLoopRhs(z, A, B, C, D, K, L, N, rVec, n);
            [~, Z] = ode45(odeFn, tGrid, [x0; xh0], opts);

            X = Z(:, 1:n).';
            Xhat = Z(:, n+1:end).';
            Xtilde = X - Xhat;
            U = (N * rVec) * ones(1, numel(tGrid)) - K * Xhat;
            Y = C * X + D * U;
            Yhat = C * Xhat + D * U;
            Ey = Y - Yhat;
            feedthroughCancelErr = max(abs(Ey - C * Xtilde), [], 'all');
            xtildeNorm = vecnorm(Xtilde, 2, 1);

            % Cross-compare against Python reference arrays
            yPy = toMatrix(pl.simulation.trajectories.y, p, numel(tGrid));
            xtildePy = pl.simulation.trajectories.xtilde_norm(:).';

            maxDiffY = max(abs(Y - yPy), [], 'all');
            maxDiffXt = max(abs(xtildeNorm - xtildePy));
            ssErr = norm(Y(:, end) - rVec, inf);

            % Verify desired pole placement accuracy (handles repeated poles)
            desCtrl = arrayfun(@(s) s.re + 1i * s.im, pl.desired_poles_ctrl);
            desObs  = arrayfun(@(s) s.re + 1i * s.im, pl.desired_poles_obs);
            ctrlPoleErr = spectralHausdorff(eig(A - B*K), desCtrl(:));
            obsPoleErr  = spectralHausdorff(eig(A - L*C), desObs(:));

            passFlag = (maxDiffY < 1e-6) && (maxDiffXt < 1e-6) && ...
                       (prefilterDiff < 1e-10) && (sepSpecErr < 1e-8) && ...
                       (ctrlPoleErr < 1e-5) && (obsPoleErr < 1e-5) && ...
                       (feedthroughCancelErr < 1e-12) && (gramFinDiff < 1e-10);
            allPassed = allPassed && passFlag;

            pRes.status = ternary(passFlag, 'PASS', 'FAIL');
            pRes.prefilter_py_diff = prefilterDiff;
            pRes.ctrl_pole_placement_err = ctrlPoleErr;
            pRes.obs_pole_placement_err = obsPoleErr;
            pRes.separation_spectrum_err = sepSpecErr;
            pRes.feedthrough_cancel_err = feedthroughCancelErr;
            pRes.ss_tracking_err_inf = ssErr;
            pRes.max_abs_diff_y_vs_python = maxDiffY;
            pRes.max_abs_diff_xtilde_vs_python = maxDiffXt;
            pRes.xtilde_norm_final = xtildeNorm(end);

            fprintf('[%s] %s | max|dY|=%.2e | max|dXt|=%.2e | sep=%.2e | cancel=%.2e | ess=%.2e\n', ...
                pname, pRes.status, maxDiffY, maxDiffXt, sepSpecErr, feedthroughCancelErr, ssErr);
        else
            % Degenerate uncontrollable plant check
            expectedReject = (~pRes.controllable) && (~pRes.stabilizable) && (~isHurwitz) && (~gramInf.exists);
            allPassed = allPassed && expectedReject;
            pRes.status = ternary(expectedReject, 'REJECTED_AS_EXPECTED', 'FAIL');
            fprintf('[%s] %s | rankC=%d/%d | stab=%d | W_inf=%d | gramDiff=%.2e\n', ...
                pname, pRes.status, rankC, n, isStab, gramInf.exists, gramFinDiff);
        end

        out.plants.(pname) = pRes;
    end

    out.overall_status = ternary(allPassed, 'PASS', 'FAIL');
    fid = fopen(mlJsonPath, 'w', 'n', 'UTF-8');
    assert(fid ~= -1, 'Cannot open output file: %s', mlJsonPath);
    fwrite(fid, jsonencode(out, 'PrettyPrint', true), 'char');
    fclose(fid);

    fprintf('=== TATTO-04 MATLAB CROSS-VALIDATION: %s ===\n', out.overall_status);
    fprintf('Saved: %s\n', mlJsonPath);
    assert(allPassed, 'One or more MATLAB cross-validation checks failed!');
end

function M = toMatrix(raw, rows, cols)
    if iscell(raw)
        M = zeros(rows, cols);
        for r = 1:rows
            rowVals = raw{r};
            for c = 1:cols
                if iscell(rowVals)
                    M(r, c) = double(rowVals{c});
                else
                    M(r, c) = double(rowVals(c));
                end
            end
        end
    else
        arr = double(raw);
        if isequal(size(arr), [rows, cols])
            M = arr;
        elseif isequal(size(arr), [cols, rows]) && (rows == 1 || cols == 1)
            M = arr.';
        else
            M = reshape(arr, rows, cols);
        end
    end
end

function dz = closedLoopRhs(z, A, B, C, D, K, L, N, rVec, n)
    x = z(1:n);
    xhat = z(n+1:end);
    u = N * rVec - K * xhat;
    y = C * x + D * u;
    yhat = C * xhat + D * u;
    ey = y - yhat;
    xdot = A * x + B * u;
    xhatdot = A * xhat + B * u + L * ey;
    dz = [xdot; xhatdot];
end

function Wc = vanLoanGram(A, B, T)
    n = size(A, 1);
    M = [-A, B * B.'; zeros(n, n), A.'] * T;
    E = expm(M);
    F12 = E(1:n, n+1:end);
    F22 = E(n+1:end, n+1:end);
    Wc = F22.' * F12;
    Wc = 0.5 * (Wc + Wc.');
end

function W = lyapKron(A, Q)
    % Solves A*W + W*A.' + Q = 0 exactly via Kronecker system
    n = size(A, 1);
    Kmat = kron(eye(n), A) + kron(A, eye(n));
    vecW = Kmat \ (-Q(:));
    W = reshape(vecW, n, n);
    W = 0.5 * (W + W.');
end

function uniq = clusterEigs(eigsIn, tol)
    uniq = [];
    for idx = 1:numel(eigsIn)
        lam = eigsIn(idx);
        if isempty(uniq) || all(abs(uniq - lam) >= tol)
            uniq(end+1, 1) = lam; %#ok<AGROW>
        end
    end
end

function d = spectralHausdorff(a, b)
    d1 = max(arrayfun(@(x) min(abs(b - x)), a));
    d2 = max(arrayfun(@(x) min(abs(a - x)), b));
    d = max(d1, d2);
end

function s = ternary(cond, a, b)
    if cond
        s = a;
    else
        s = b;
    end
end
