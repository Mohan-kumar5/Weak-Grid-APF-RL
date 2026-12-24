% check_lut.m
% Runs model_lut2 with the Lookup Table gains at four conditions that already have a
% trusted Simulink result, and prints THD and DC link next to that earlier result.
% Keep the model_lut2 Simulink window open and this file next to rl_lookup_all.mat.

mdl = 'model_lut2';
load_system(mdl);
load('rl_lookup_all.mat');

%          wind  SCR   THD measured earlier with the same RL gains typed in
tests = [  0.5   2     0.63;
           1.0   3     0.70;
           1.5   3     1.68;
           2.0   3     4.94 ];

for k = 1:size(tests, 1)
    w = tests(k,1); s = tests(k,2);
    in = Simulink.SimulationInput(mdl);
    in = in.setVariable('wind', w);
    in = in.setVariable('Ssc',  s*2e6);
    in = in.setModelParameter('StopTime', '0.25');
    o = sim(in);

    thd = thd_of(o.ScopeData1);
    [dcm, dcs] = dc_of(o.DCdata);
    g = [interp2(scr_bp, wind_bp, Kp_i_tab,  s, w), interp2(scr_bp, wind_bp, Ki_i_tab,  s, w), ...
         interp2(scr_bp, wind_bp, Kp_dc_tab, s, w), interp2(scr_bp, wind_bp, Ki_dc_tab, s, w)];

    flag = '';
    if abs(thd - tests(k,3)) > 0.3, flag = '   <-- DIFFERENT from earlier run'; end
    fprintf('wind %.2f SCR %d | THD %.2f (earlier %.2f) | DC %.1f V +/- %.1f | table gains [%.3f %.2f %.3f %.2f]%s\n', ...
        w, s, thd, tests(k,3), dcm, dcs, g(1), g(2), g(3), g(4), flag);
end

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
    t = d.time; v = squeeze(d.signals.values);
    if size(v,1) ~= numel(t), v = v.'; end
    idx = t >= 0.2 & t <= 0.24;
    m = mean(v(idx,1)); sd = std(v(idx,1));
end
