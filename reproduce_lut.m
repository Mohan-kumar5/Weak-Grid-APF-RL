function reproduce_lut(outDir, caseLimit)
% Reproduce LUT and gate-off comparison, without modifying original model.
% MATLAB + Simulink R2024b / associated SPS libraries required.
if nargin < 1, outDir='lut-fresh'; end
if nargin < 2, caseLimit=15; end
validateattributes(caseLimit,{'numeric'},{'scalar','integer','positive','<=',15});
assert(~isfolder(outDir),'Choose a new output directory.');
mkdir(outDir);
L=load('rl_lookup_all.mat');
A=readtable('rl_gain_table_all.csv');
T=readtable('lut_results.csv');
assert(height(T)==15 && height(A)==15,'Unexpected table size.');
fields={'Kp_i_tab','Ki_i_tab','Kp_dc_tab','Ki_dc_tab'};
gainColumns={'Kp_i','Ki_i','Kp_dc','Ki_dc'};
assert(numel(L.wind_bp)==7 && numel(L.scr_bp)==5 && all(diff(L.wind_bp)>0) && all(diff(L.scr_bp)>0),'Unexpected breakpoints.');
maxGainDelta=0;
for k=1:height(A)
    for j=1:numel(fields)
        pred=interp2(L.scr_bp,L.wind_bp,L.(fields{j}),A.SCR(k),A.wind(k));
        maxGainDelta=max(maxGainDelta,abs(pred-A.(gainColumns{j})(k)));
    end
end
fid=fopen(fullfile(outDir,'lut_integrity.txt'),'w');
fprintf(fid,'MATLAB %s\nMax direct gain CSV vs MAT node delta: %.12g\n',version,maxGainDelta);
fclose(fid);
assert(maxGainDelta<=0.000501,'LUT does not match CSV grid within three-decimal rounding.');
mdls={'model_lut2','model_noapf'};
labels=["LUT_APF","GATE_OFF_BRIDGE_CONNECTED"];
R=table('Size',[0,14],'VariableTypes',{'string','double','double','double','double','double','double','double','double','double','double','double','string','string'}, ...
    'VariableNames',{'method','wind','SCR','phaseA_THD','phaseB_THD','phaseC_THD','phaseA_fundamental_rms','DCmean','DCstd','archived_LUT_A_THD','delta_vs_archived_LUT','wall_seconds','status','error_identifier'});
for k=1:caseLimit
    for m=1:2
        mdl=mdls{m}; t0=tic;
        thd=[NaN NaN NaN]; fund=NaN; dcm=NaN; dcs=NaN; old=NaN; delta=NaN; status="ERROR"; id="";
        if m==1, old=T.THD(k); end
        try
            load_system(mdl);
            in=Simulink.SimulationInput(mdl);
            for field=["wind_bp","scr_bp",string(fields)]
                in=in.setVariable(char(field),L.(char(field)));
            end
            in=in.setVariable('wind',T.wind(k));
            in=in.setVariable('Ssc',T.SCR(k)*2e6);
            in=in.setModelParameter('StopTime','0.25');
            o=sim(in);
            d=o.ScopeData1; t=d.time; v=squeeze(d.signals.values);
            if size(v,1)~=numel(t),v=v.';end
            assert(size(v,1)==numel(t) && size(v,2)>=3,'Expected three-phase voltage.');
            fs=20e3; tu=(0.2:1/fs:0.24-1/fs)';
            y=interp1(t,v(:,1:3),tu); assert(all(isfinite(y),'all'),'Invalid waveform.');
            Y=abs(fft(y,[],1))/size(y,1)*2; h=2*(1:50)+1;
            assert(all(Y(h(1),:)>1e-9),'Zero fundamental.');
            thd=100*sqrt(sum(Y(h(2:end),:).^2,1))./Y(h(1),:); fund=Y(h(1),1)/sqrt(2);
            d=o.DCdata;t=d.time;v=squeeze(d.signals.values);if size(v,1)~=numel(t),v=v.';end
            idx=t>=0.2 & t<=0.24; dcm=mean(v(idx,1)); dcs=std(v(idx,1));
            assert(all(isfinite([thd,fund,dcm,dcs])),'Invalid metrics.');
            if m==1
                delta=thd(1)-old;
                if abs(delta)<=0.1,status="MATCH_SCREEN";else,status="DIFFERENT";end
            else
                status="NEW_GATE_OFF_CASE";
            end
            % Model remains loaded for repeated runs. Change is not saved.
        catch ME
            id=string(ME.identifier); if strlength(id)==0,id="unspecified";end
            if bdIsLoaded(mdl),close_system(mdl,0);end
        end
        R(end+1,:)={labels(m),T.wind(k),T.SCR(k),thd(1),thd(2),thd(3),fund,dcm,dcs,old,delta,toc(t0),status,id};
        writetable(R,fullfile(outDir,'fresh_lut_gateoff.csv'));
        fprintf('%s | wind %.2f SCR %g | phase THD [%.3f %.3f %.3f] | %s\n',labels(m),T.wind(k),T.SCR(k),thd,status);
    end
end
for mm=1:numel(mdls), if bdIsLoaded(mdls{mm}), close_system(mdls{mm},0); end; end
fprintf('Completed %d cases, %d errors.\n',height(R),nnz(R.status=="ERROR"));
assert(all(R.status~="ERROR"),'Some simulations failed.');
end


