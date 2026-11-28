% Regenerate the plotted points of Figure 6b with MATLAB / GNU Octave and compare them with the
% published (PDF) values in compare.csv, written by replay.py. Run from this folder.
% MATLAB: rng('default') is the Mersenne Twister with seed 5489. Octave loads the same state.
if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
tol = 0.004;                                  % rad; the PDF stores coordinates in 0.06 pt steps

rand(5646, 1);                                % draws 0-5645: not used by Figure 6b
raw_phase = -3.6 + 7.2 * rand(99, 4);         % four "Raw Phase" series, draws 5646-6041
processed_phase = -0.1 + 0.25 * rand(99, 1);  % "Processed Phase" line, draws 6042-6140

% compare with compare.csv (columns: point, series, package_index, draw, published, ...)
c = dlmread('compare.csv', ',', 1, 0);
published = c(:, 5);
point = c(:, 1);
draw = c(:, 4);
generated = [raw_phase(:); processed_phase(:)];   % series 1-4 then processed, in draw order
% row of generated for each draw: draw 5646 is generated(1)
g = generated(draw - 5645);
claimed = point ~= 1;                         % point 1 is listed but not claimed
ok = abs(published - g) <= tol & claimed;
fprintf('largest |published - generated| among claimed points: %.4f rad\n', max(abs(published(claimed) - g(claimed))));
fprintf('%d of %d claimed points reproduced in MATLAB/Octave\n', nnz(ok), nnz(claimed));
