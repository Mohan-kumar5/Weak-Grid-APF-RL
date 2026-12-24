mdl = 'model_lut2';
load_system(mdl);
load('rl_lookup_all.mat');
winds = [0.5 1 1.5 1.75 2]; scrs = [2 3 4];
res = [];
for w = winds
    for s = scrs
        in = Simulink.SimulationInput(mdl);
        in = in.setVariable('wind', w);
        in = in.setVariable('Ssc', s*2e6);
        in = in.setModelParameter('StopTime', '0.25');
        o = sim(in);
        thd = thd_of(o.ScopeData1);
        [dcm, dcs] = dc_of(o.DCdata);
        res(end+1,:) = [w s thd dcm dcs]; %#ok<AGROW>
        fprintf('wind %.2f SCR %d | THD %.2f | DC %.1f +/- %.1f\n', w, s, thd, dcm, dcs);
    end
end
writetable(array2table(res, 'VariableNames', {'wind','SCR','THD','DCmean','DCstd'}), 'lut_results.csv');
fprintf('\n%d of 15 under 5%% THD\n', sum(res(:,3) < 5));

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