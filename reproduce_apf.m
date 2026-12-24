function reproduce_apf(outDir, caseLimit)
% Re-run archived stage-1 cases WITHOUT altering original input CSV or model.
% Start MATLAB R2024b from a disposable copy of the repo.
% reproduce_apf('fresh-run', 32) reproduces the archived verification table.
% Each case result is checkpointed; any failure is recorded rather than hidden.
if nargin < 1, outDir = 'fresh-run'; end
if nargin < 2, caseLimit = 32; end
validateattributes(caseLimit, {'numeric'}, {'scalar','integer','positive','<=',32});
assert(~isfolder(outDir), 'Output folder already exists; use a fresh path.');
mkdir(outDir);
T = readtable('verify_results.csv', 'TextType', 'string');
assert(height(T)==32, 'Expected archived 32-row verification table.');
fid = fopen(fullfile(outDir,'matlab_environment.txt'),'w');
assert(fid>=0,'Cannot create environment log.');
fprintf(fid,'MATLAB release: %s\nMATLAB version: %s\n', version('-release'), version);
products = ver;
for k=1:numel(products)
    fprintf(fid,'%s | %s\n',products(k).Name,products(k).Version);
end
fclose(fid);
model = 'model_stage1';
load_system(model);
cleanupModel = onCleanup(@()close_system(model,0));
fid = fopen(fullfile(outDir,'model_runtime_config.txt'),'w');
for key = ["Solver","SolverType","FixedStep","MaxStep","StartTime","StopTime","ReturnWorkspaceOutputs"]
    fprintf(fid,'%s: %s\n',key,string(get_param(model,char(key))));
end
fclose(fid);
% Tolerance is a screening threshold, not a statistically validated equivalence margin.
tolTHD=0.1; tolDC=1.0;
R = table('Size',[0,15], ...
    'VariableTypes',{'double','string','double','double','double','double','double','double','double','double','double','double','double','string','string'}, ...
    'VariableNames',{'row','set','wind','SCR','archived_THD','fresh_THD','THD_delta','archived_DCmean','fresh_DCmean','DC_delta','archived_DCstd','fresh_DCstd','wall_seconds','status','error_identifier'});
% Interleave low and high conditions with their paired fixed baselines first.
order=[1,16+2,15,32,17,16];
order=[order,setdiff(1:height(T),order,'stable')];
for i=order(1:caseLimit)
    r=T(i,:); t0=tic; thd=NaN; dcm=NaN; dcs=NaN; status="ERROR"; errorId="";
    try
        in=Simulink.SimulationInput(model);
        for k=["Kp_i","Ki_i","Kp_dc","Ki_dc"]
            in=in.setVariable(char(k),r.(char(k)));
        end
        in=in.setVariable('Ssc',r.SCR*2e6);
        in=in.setVariable('wind',r.wind);
        in=in.setModelParameter('StopTime','0.25');
        o=sim(in);
        d=o.ScopeData1; t=d.time; v=squeeze(d.signals.values);
        if size(v,1)~=numel(t), v=v.'; end
        assert(size(v,1)==numel(t),'Unexpected voltage signal shape.');
        fs=20e3; tu=(0.2:1/fs:0.24-1/fs)';
        y=interp1(t,v(:,1),tu);
        assert(all(isfinite(y)),'Nonfinite voltage samples.');
        N=numel(y); Y=abs(fft(y))/N*2; kk=2*(1:50)+1;
        assert(Y(kk(1))>1e-9,'Fundamental too small.');
        thd=100*sqrt(sum(Y(kk(2:end)).^2))/Y(kk(1));
        d=o.DCdata; t=d.time; v=squeeze(d.signals.values);
        if size(v,1)~=numel(t), v=v.'; end
        idx=t>=0.2 & t<=0.24;
        assert(any(idx),'Missing DC-link analysis window.');
        dcm=mean(v(idx,1)); dcs=std(v(idx,1));
        assert(all(isfinite([thd,dcm,dcs])),'Nonfinite metric.');
        if abs(thd-r.sim_THD)<=tolTHD && abs(dcm-r.DCmean)<=tolDC
            status="MATCH_SCREEN";
        else
            status="DIFFERENT";
        end
    catch ME
        errorId=string(ME.identifier);
        if strlength(errorId)==0, errorId="unspecified"; end
    end
    R(end+1,:)={i,r.set,r.wind,r.SCR,r.sim_THD,thd,thd-r.sim_THD,r.DCmean,dcm,dcm-r.DCmean,r.DCstd,dcs,toc(t0),status,errorId};
    writetable(R,fullfile(outDir,'fresh_verification.csv'));
    fprintf('Row %d | %s wind %.2f SCR %g | THD %.4f -> %.4f | %s | %.1fs\n',i,r.set,r.wind,r.SCR,r.sim_THD,thd,status,R.wall_seconds(end));
end
fprintf('Completed %d/%d cases; screen matches %d, different %d, errors %d.\n',height(R),caseLimit,nnz(R.status=="MATCH_SCREEN"),nnz(R.status=="DIFFERENT"),nnz(R.status=="ERROR"));
assert(all(R.status~="ERROR"),'Some simulations failed. Inspect fresh_verification.csv.');
end

