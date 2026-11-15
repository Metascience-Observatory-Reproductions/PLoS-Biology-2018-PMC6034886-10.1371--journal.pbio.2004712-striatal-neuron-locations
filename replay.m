% Regenerate the neuron locations (ML, DV) in S1 Data sheets Fig3F and Fig4C of PMC6034886
% (Nagy, Takeuchi & Berenyi, PLoS Biol 2018; 16(6): e2004712). Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same state is loaded from
% mt19937_seed5489_state.txt (624 words plus the position word); the first two draws are then
% 0.8147 and 0.9058.
%
% One stream, drawn in this order (N = 289 cells):
%   u(1:289)     ML of the 289 cells          ML = (3.05 + 0.1*bin) + 0.1*u
%   u(290:578)   DV of the 289 cells          DV = (50 + 75*bin)    + 75*u
%   u(579:867)   second ML draw (aVis+ cells) ML = (3.05 + 0.1*bin) + 0.1*u(idx)
%   u(868:1156)  second DV draw (aVis+ cells) DV = (50 + 75*bin)    + 75*u(idx)
% bin is an integer per cell, taken from the published "All cells" value (nearest bin).

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
N = 289;
u = rand(4*N, 1);
fprintf('first draws: %.4f %.4f\n', u(1), u(2));

pvis_idx = [22 23 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 51 52 60];   % 1-based cell index of each pVis+ cell (Fig3F)
avis_idx = [1 2 3 8 9 12 13 14 15 16 23 24 26 28 29 30 31 32 37 38 42 43 44 45 48 49 50 51 54 56 57 60 61 63 64 65 66 67 68 69 71 73 74 81 83 84 85 86 87 89 91 92 100 101 103 104 107 114 115 116 117 118 119 120 121 123 124 125 127 130 131 133 135 138 140 141 143 144 145 146 149 150 155 157 158 159 164 165 166 168 169 170 171 173 174 175 177 178 180 181 183 184 190 193 194 195 211 215 218 219 221 225 226 230 231 235 236 237 238 241 243 248 251 252 253 254 258 259 260 270 271 272 273 275 276 277 278 280 281];  % 1-based cell index of each aVis+ cell (Fig4C)

% read the transcription: sheet, group, xlsx_row, ML, DV
fid = fopen('fig3f_fig4c_locations.csv'); fgetl(fid);
sh = {}; gr = {}; ml = []; dv = [];
while true
  l = fgetl(fid); if ~ischar(l), break; end
  f = strsplit(l, ',', 'CollapseDelimiters', false);
  sh{end+1} = f{1}; gr{end+1} = f{2}; ml(end+1) = str2double(f{4}); dv(end+1) = str2double(f{5});
end
fclose(fid);
sh = sh(:); gr = gr(:); ml = ml(:); dv = dv(:);

% nearest bin k (k0-1, k0, k0+1) for which (b0 + st*k) + st*u is closest to the published value
pickmin = @(C, D) C(sub2ind(size(C), (1:size(C,1))', (D == min(D, [], 2)) * (1:3)'));
cand = @(pub, b0, st) floor((pub - b0) / st) + [-1 0 1];
nearest = @(pub, uu, b0, st) pickmin(cand(pub, b0, st), abs(pub - ((b0 + st*cand(pub, b0, st)) + st*uu)));
% half a unit of the 15th significant digit (what Excel stores) plus 4 ulp of arithmetic
tol = @(v) 0.5 * 10.^(floor(log10(abs(v))) - 14) + 4 * eps(abs(v));

total = 0; good = 0; worst = 0;
sheets = {'Fig3F', 'Fig4C'}; subs = {'pVis+ cells', 'aVis+ cells'}; idxs = {pvis_idx, avis_idx};
for s = 1:2
  a = strcmp(sh, sheets{s}) & strcmp(gr, 'All cells');
  mla = ml(a); dva = dv(a);
  kml = nearest(mla, u(1:N), 3.05, 0.1);
  kdv = nearest(dva, u(N+1:2*N), 50, 75);
  gml = (3.05 + 0.1*kml) + 0.1*u(1:N);
  gdv = (50 + 75*kdv) + 75*u(N+1:2*N);
  b = strcmp(sh, sheets{s}) & strcmp(gr, subs{s});
  idx = idxs{s}(:);
  if s == 1      % pVis+ reuse their own cell's first draws
    pml = (3.05 + 0.1*kml(idx)) + 0.1*u(idx);
    pdv = (50 + 75*kdv(idx)) + 75*u(N+idx);
  else           % aVis+: second draws, bin of the same cell in "All cells"
    pml = (3.05 + 0.1*kml(idx)) + 0.1*u(2*N+idx);
    pdv = (50 + 75*kdv(idx)) + 75*u(3*N+idx);
  end
  pubs = {mla, dva, ml(b), dv(b)}; gens = {gml, gdv, pml, pdv};
  for j = 1:4
    x = pubs{j}; g = gens{j};
    total = total + numel(x);
    good = good + sum(abs(x - g) <= tol(x));
    worst = max(worst, max(abs(x - g) ./ abs(x)));
  end
end
fprintf('largest relative difference: %.2g\n', worst);
fprintf('%d of %d values reproduced in MATLAB/Octave.\n', good, total);
