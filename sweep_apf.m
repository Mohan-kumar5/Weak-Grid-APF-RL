mdl = 'model_stage1';
load_system(mdl);

winds = [0.5 1 1.5];
SCRs  = [2 3 4];
nGain = 20;

base = [0.02 10 0.1 5];
lo = [0.03 4 0.05 2.5];
hi = [0.15 20 0.2 10];
rng(1);

rows = [];
for w = winds
  for scr = SCRs
    G = [base; lo + (hi-lo).*rand(nGain,4)];
    for g = 1:size(G,1)
      in = Simulink.SimulationInput(mdl);
      in = in.setVariable('Kp_i',  G(g,1));
      in = in.setVariable('Ki_i',  G(g,2));
      in = in.setVariable('Kp_dc', G(g,3));
      in = in.setVariable('Ki_dc', G(g,4));
      in = in.setVariable('Ssc',   scr*2e6);
      in = in.setVariable('wind',  w);
      in = in.setModelParameter('StopTime','0.25');
      try
        o = sim(in);
        [thd,fund] = thd_of(o.ScopeData1);
        [dcm,dcs]  = dc_of(o);
      catch
        thd = NaN; fund = NaN; dcm = NaN; dcs = NaN;
      end
      rows(end+1,:) = [w scr G(g,:) thd fund dcm dcs]; %#ok<AGROW>
      fprintf('wind %.1f SCR %d gains [%.3g %.3g %.3g %.3g] -> THD %.2f%%, DC %.0f V\n', ...
              w, scr, G(g,:), thd, dcm);
    end
  end
end

T = array2table(rows, 'VariableNames', ...
  {'wind','SCR','Kp_i','Ki_i','Kp_dc','Ki_dc','THD','Fund','DCmean','DCstd'});
writetable(T, 'sweep_results2.csv');
disp(T(1:min(10,height(T)),:));

function [thd,fund] = thd_of(d)
  t = d.time; v = squeeze(d.signals.values);
  if size(v,1) ~= numel(t), v = v.'; end
  fs = 20e3; tu = (0.2:1/fs:0.2+0.04-1/fs)';
  y = interp1(t, v(:,1), tu);
  N = numel(y); Y = abs(fft(y))/N*2; k = 2*(1:50)+1;
  thd = 100*sqrt(sum(Y(k(2:end)).^2))/Y(k(1));
  fund = Y(k(1));
end

function [m,s] = dc_of(o)
  m = NaN; s = NaN;
  try
    d = o.DCdata; t = d.time; x = squeeze(d.signals.values);
    i = t >= 0.2; m = mean(x(i)); s = std(x(i));
  catch
  end
end