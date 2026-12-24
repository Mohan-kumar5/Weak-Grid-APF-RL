% wind_sweep.m - THD vs wind output at one SCR, in order: No APF vs RL-tuned APF
scr = input('Enter SCR (2 to 4, press Enter for 3): ');
if isempty(scr), scr = 3; end
winds = [0.5 0.75 1.0 1.25 1.5];     % edit this list; keep values between 0.5 and 2

open_system('model_lut2');
load('rl_lookup_all.mat');
mdls = {'model_noapf','model_lut2'};
thd = zeros(numel(winds), 2);

for i = 1:numel(winds)
    for k = 1:2
        in = Simulink.SimulationInput(mdls{k});
        in = in.setVariable('wind', winds(i));
        in = in.setVariable('Ssc',  scr*2e6);
        in = in.setModelParameter('StopTime', '0.25');
        o = sim(in);
        thd(i,k) = thd_of(o.ScopeData1);
    end
    fprintf('wind %.2f | No APF %.2f %% | RL APF %.2f %%\n', winds(i), thd(i,1), thd(i,2));
end

status = repmat("under 5%", numel(winds), 1);
status(thd(:,2) >= 5) = "ABOVE 5%";
T = table(winds(:), thd(:,1), thd(:,2), status, ...
    'VariableNames', {'Wind','NoAPF_THD','RL_APF_THD','RL_status'});
disp(T)

figure('Color','w');
plot(winds, thd(:,1), 'o-', 'LineWidth', 1.8); hold on
plot(winds, thd(:,2), 's-', 'LineWidth', 1.8);
yline(5, 'r--', '5% limit');
grid on; xlabel('Wind output (per unit)'); ylabel('PCC voltage THD (%)');
title(sprintf('THD vs wind output, SCR %.2f', scr));
legend('No APF', 'APF with RL gains', 'Location', 'northwest');
saveas(gcf, sprintf('wind_sweep_scr%.1f.png', scr));

% ======================= local function =======================
function thd = thd_of(d)
    t = d.time; v = squeeze(d.signals.values);
    if size(v,1) ~= numel(t), v = v.'; end
    fs = 20e3; tu = (0.2:1/fs:0.2+0.04-1/fs)';
    y = interp1(t, v(:,1), tu);
    N = numel(y); Y = abs(fft(y))/N*2; k = 2*(1:50)+1;
    thd = 100*sqrt(sum(Y(k(2:end)).^2))/Y(k(1));
end