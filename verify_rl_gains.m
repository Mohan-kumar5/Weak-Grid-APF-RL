% verify_rl_gains.m
% Runs the RL-chosen gains in the real Simulink model and compares with the surrogate.
% Also measures the DC link (the sweeps above Kp_i = 0.15 never logged it).
%
% Put this file in the MATLAB folder with model_stage1.slx, rl_gain_table_all.csv and
% rl_gain_table_holdout.csv (use the two included CSV files). Use a plain
% New Script (.m), NOT a Live Script. Needs the Command Window variables to be free:
% this script sets Kp_i, Ki_i, Kp_dc, Ki_dc, Ssc, wind itself through SimulationInput.
%
% 32 runs (15 RL + 2 held-out RL + 15 high-Kp fixed). Set runFixedHighKp = false to skip the last 15.

mdl = 'model_stage1';
runFixedHighKp = true;
fixedHigh = [0.9 14 0.1 6];          % Kp_i Ki_i Kp_dc Ki_dc  (your measured high-Kp fixed set)

load_system(mdl);
A = readtable('rl_gain_table_all.csv');
H = readtable('rl_gain_table_holdout.csv');

% ---- build the list of runs: {label, wind, SCR, gains, surrogate THD} ----
runs = {};
for i = 1:height(A)
    runs(end+1,:) = {'RL_all', A.wind(i), A.SCR(i), ...
        [A.Kp_i(i) A.Ki_i(i) A.Kp_dc(i) A.Ki_dc(i)], A.RL_THD(i)};
end
for i = 1:height(H)                  % only the two conditions the holdout surrogate never saw
    if (H.wind(i) == 1.5 && H.SCR(i) == 3) || (H.wind(i) == 1.75 && H.SCR(i) == 4)
        runs(end+1,:) = {'RL_holdout', H.wind(i), H.SCR(i), ...
            [H.Kp_i(i) H.Ki_i(i) H.Kp_dc(i) H.Ki_dc(i)], H.RL_THD(i)};
    end
end
if runFixedHighKp
    for i = 1:height(A)
        runs(end+1,:) = {'fixed_highKp', A.wind(i), A.SCR(i), fixedHigh, A.highKp_THD(i)};
    end
end

% ---- run them ----
n = size(runs, 1);
res = table('Size', [n 11], ...
    'VariableTypes', [{'string'}, repmat({'double'}, 1, 10)], ...
    'VariableNames', {'set','wind','SCR','Kp_i','Ki_i','Kp_dc','Ki_dc', ...
                      'sim_THD','surr_THD','DCmean','DCstd'});
for k = 1:n
    g = runs{k,4}; w = runs{k,2}; s = runs{k,3};
    in = Simulink.SimulationInput(mdl);
    in = in.setVariable('Kp_i',  g(1));
    in = in.setVariable('Ki_i',  g(2));
    in = in.setVariable('Kp_dc', g(3));
    in = in.setVariable('Ki_dc', g(4));
    in = in.setVariable('Ssc',   s*2e6);
    in = in.setVariable('wind',  w);
    in = in.setModelParameter('StopTime', '0.25');
    o = sim(in);
    thd = thd_of(o.ScopeData1);
    [dcm, dcs] = dc_of(o.DCdata);
    res(k,:) = {string(runs{k,1}), w, s, g(1), g(2), g(3), g(4), thd, runs{k,5}, dcm, dcs};
    fprintf('%-13s wind %.2f SCR %d  sim THD %.2f  (surrogate %.2f)  DC %.1f V +/- %.1f\n', ...
        runs{k,1}, w, s, thd, runs{k,5}, dcm, dcs);
    writetable(res(1:k,:), 'verify_results.csv');     % saved after every run
end

% ---- summary ----
sets = unique(res.set, 'stable');
for i = 1:numel(sets)
    r = res(res.set == sets(i), :);
    fprintf('\n%s: %d runs, %d under 5%% THD, max |DC - 800| = %.1f V, mean |sim - surrogate| = %.2f\n', ...
        sets(i), height(r), sum(r.sim_THD < 5), max(abs(r.DCmean - 800)), mean(abs(r.sim_THD - r.surr_THD)));
end
disp('Saved verify_results.csv');

% ======================= local functions =======================
function thd = thd_of(d)
    t = d.time; v = squeeze(d.signals.values);
    if size(v,1) ~= numel(t), v = v.'; end
    fs = 20e3; tu = (0.2:1/fs:0.2+0.04-1/fs)';
    y = interp1(t, v(:,1), tu);
    N = numel(y); Y = abs(fft(y))/N*2; k = 2*(1:50)+1;
    thd = 100*sqrt(sum(Y(k(2:end)).^2))/Y(k(1));
end

function [m, sd] = dc_of(d)
    % assumes DCdata is a "Structure With Time", like ScopeData1
    t = d.time; v = squeeze(d.signals.values);
    if size(v,1) ~= numel(t), v = v.'; end
    idx = t >= 0.2 & t <= 0.24;
    m = mean(v(idx,1)); sd = std(v(idx,1));
end

