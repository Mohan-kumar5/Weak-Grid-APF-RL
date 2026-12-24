% live_demo.m - before (No APF) vs after (RL filter via LUT)
% Type wind and SCR when asked. Valid range: wind 0.5 to 2, SCR 2 to 4.

open_system('model_lut2');
if ~isfile('model_noapf.slx')
    load_system('model_lut2');
    save_system('model_lut2','model_noapf');
    ub = find_system('model_noapf','SearchDepth',1,'MaskType','Universal Bridge');
    ph = get_param(ub{1},'PortHandles');
    delete_line(get(ph.Inport(1),'Line'));
    save_system('model_noapf'); bdclose('all');
end
load('rl_lookup_all.mat');

while true
    w = input('Enter wind (0.5 to 2, or 0 to quit): ');
    if isempty(w) || w == 0, break; end
    scr = input('Enter SCR (2 to 4): ');
    if w < 0.5 || w > 2 || scr < 2 || scr > 4
        disp('Outside the trained range, try again.'); continue
    end
    g = [interp2(scr_bp,wind_bp,Kp_i_tab,scr,w) interp2(scr_bp,wind_bp,Ki_i_tab,scr,w) ...
         interp2(scr_bp,wind_bp,Kp_dc_tab,scr,w) interp2(scr_bp,wind_bp,Ki_dc_tab,scr,w)];
    fprintf('RL gains from the table: Kp_i %.3f, Ki_i %.2f, Kp_dc %.3f, Ki_dc %.2f\n', g);

    mdls = {'model_noapf','model_lut2'};
    names = {'Before: No APF','After: APF with RL gains'};
    cols = {[0.85 0.33 0.1],[0.1 0.45 0.75]};
    figure('Color','w','Position',[50 50 1200 650]);
    for k = 1:2
        in = Simulink.SimulationInput(mdls{k});
        in = in.setVariable('wind', w);
        in = in.setVariable('Ssc', scr*2e6);
        in = in.setModelParameter('StopTime','0.25');
        o = sim(in);
        d = o.ScopeData1; t = d.time; v = squeeze(d.signals.values);
        if size(v,1) ~= numel(t), v = v.'; end
        tu = (0.2:1/20e3:0.24-1/20e3)'; y = interp1(t, v(:,1), tu);
        N = numel(y); Y = abs(fft(y))/N*2; kk = 2*(1:50)+1;
        thd = 100*sqrt(sum(Y(kk(2:end)).^2))/Y(kk(1));
        hv = 100*Y(kk(2:end))/Y(kk(1));          % 49 harmonics, 100 to 2500 Hz
        subplot(2,2,k); plot(tu*1000, y, 'Color', cols{k}, 'LineWidth', 1.5); grid on
        ylim([-450 450]); xlabel('Time (ms)'); ylabel('PCC phase A (V)');
        title(sprintf('%s | THD = %.2f %%', names{k}, thd));
        subplot(2,2,2+k); bar(50*(2:50), hv, 'FaceColor', cols{k}); grid on
        xlim([0 2600]); ylim([0 max(5, 1.1*max(hv))]);
        xlabel('Frequency (Hz)'); ylabel('% of fundamental'); title('Harmonics');
        fprintf('%-26s THD %.2f %%\n', names{k}, thd);
    end
    sgtitle(sprintf('PCC voltage, wind %.2f, SCR %.2f  (IEEE 519 limit 5 %%)', w, scr));
end