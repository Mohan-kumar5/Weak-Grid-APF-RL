function prospective_apf(outDir, caseLimit)
% Prospective simulation of frozen unseen combinations, no test-outcome tuning.
% Compare original default PI, original high-Kp fixed PI, and bilinearly
% interpolated original RL-selected table gains. Not a newly trained RL policy.
if nargin<1,outDir='prospective-fresh';end
if nargin<2,caseLimit=8;end
validateattributes(caseLimit,{'numeric'},{'scalar','integer','positive','<=',8});
assert(~isfolder(outDir),'Use a fresh output path.');
mkdir(outDir);
T=readtable('prospective_scenarios.csv','TextType','string');
assert(height(T)==8,'Expected eight frozen condition IDs.');
L=load('rl_lookup_all.mat'); mdl='model_stage1';load_system(mdl);
cleanupModel=onCleanup(@()close_system(mdl,0));
source=[mdl '/Three-Phase Source']; assert(strcmp(get_param(source,'ShortCircuitLevel'),'Ssc'),'Unexpected source mask.');
fields={'Kp_i_tab','Ki_i_tab','Kp_dc_tab','Ki_dc_tab'};
labels=["DEFAULT_PI","HIGH_KP_PI","INTERPOLATED_RL_TABLE"];
R=table('Size',[0,19],'VariableTypes',{'string','string','double','double','double','double','double','double','double','double','double','double','double','double','double','double','double','string','string'}, ...
 'VariableNames',{'scenario_id','method','wind','SCR','XR','Kp_i','Ki_i','Kp_dc','Ki_dc','phaseA_THD','phaseB_THD','phaseC_THD','fundamental_A_rms','DCmean','DCstd','max_DC_abs_deviation','wall_seconds','status','error_identifier'});
for k=1:caseLimit
    w=T.wind(k);scr=T.SCR(k);xr=T.XR(k);
    assert(w>=min(L.wind_bp)&&w<=max(L.wind_bp)&&scr>=min(L.scr_bp)&&scr<=max(L.scr_bp),'Outside lookup grid.');
    g=zeros(1,4);
    for j=1:4,g(j)=interp2(L.scr_bp,L.wind_bp,L.(fields{j}),scr,w);end
    assert(all(isfinite(g)),'Invalid interpolated gains.');
    G=[0.02 10 0.1 5;0.9 14 0.1 6;g];
    for j=1:3
        status="SIM_OK";id="";t0=tic;thd=[NaN NaN NaN];fund=NaN;dcm=NaN;dcs=NaN;maxdc=NaN;
        try
            in=Simulink.SimulationInput(mdl);
            names=["Kp_i","Ki_i","Kp_dc","Ki_dc"];
            for n=1:4,in=in.setVariable(char(names(n)),G(j,n));end
            in=in.setVariable('wind',w);in=in.setVariable('Ssc',scr*2e6);
            in=in.setBlockParameter(source,'XRratio',num2str(xr));
            in=in.setModelParameter('StopTime','0.25');
            o=sim(in);d=o.ScopeData1;t=d.time;v=squeeze(d.signals.values);
            if size(v,1)~=numel(t),v=v.';end
            assert(size(v,1)==numel(t)&&size(v,2)>=3,'Expected three phase voltage.');
            fs=20e3;tu=(0.2:1/fs:0.24-1/fs)';y=interp1(t,v(:,1:3),tu);
            assert(all(isfinite(y),'all'),'Invalid waveform.');
            Y=abs(fft(y,[],1))/size(y,1)*2;h=2*(1:50)+1;
            assert(all(Y(h(1),:)>1e-9),'Fundamental too small.');
            thd=100*sqrt(sum(Y(h(2:end),:).^2,1))./Y(h(1),:);
            fund=Y(h(1),1)/sqrt(2);d=o.DCdata;t=d.time;v=squeeze(d.signals.values);
            if size(v,1)~=numel(t),v=v.';end
            idx=t>=0.2&t<=0.24;dcm=mean(v(idx,1));dcs=std(v(idx,1));maxdc=max(abs(v(:,1)-800));
            assert(all(isfinite([thd,fund,dcm,dcs,maxdc])),'Invalid metric.');
        catch ME
            status="ERROR";id=string(ME.identifier);if strlength(id)==0,id="unspecified";end
        end
        R(end+1,:)={T.scenario_id(k),labels(j),w,scr,xr,G(j,1),G(j,2),G(j,3),G(j,4),thd(1),thd(2),thd(3),fund,dcm,dcs,maxdc,toc(t0),status,id};
        writetable(R,fullfile(outDir,'prospective_results.csv'));
        fprintf('%s | %s | phase A/B/C THD [%.3f %.3f %.3f] | %s\n',T.scenario_id(k),labels(j),thd,status);
    end
end
fprintf('Completed %d cases, %d errors.\n',height(R),nnz(R.status=="ERROR"));
assert(all(R.status~="ERROR"),'Some simulations failed.');
end

