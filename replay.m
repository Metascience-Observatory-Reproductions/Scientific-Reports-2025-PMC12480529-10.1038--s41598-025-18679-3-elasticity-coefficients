% Regenerate the first four rows of Table 2 ("Elasticity and coefficients for each time") of Choi, Im,
% Lee, Chung & Lee, "Operating strategy for load service entities using flexible real-time pricing
% through stochastic dual dynamic programming", Scientific Reports 15, 33576 (2025),
% https://doi.org/10.1038/s41598-025-18679-3, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
% rng('default'); z = randn(23, 4): column k is hours 1-23 of row k of the table (alpha_t,t, alpha_t,t-1,
% alpha_t,t-2, alpha_t,0), printed as round(a + b*z, 2).  Hour 24 of each row and the whole alpha_t row
% are not from this stream.  The blocks are the same as in replay.py (hour ranges, a, b); the (a, b)
% pairs are fitted to the published values, not taken from the paper.  Hours 17 and 18 of alpha_t,0
% equal each other's draw; hours 1 and 14 of alpha_t,0 are not reproduced.
%
% MATLAB: rng('default'); randn is MATLAB's own.  Octave's randn is a different algorithm, so there
% the same Mersenne Twister state (mt19937_seed5489_state.txt: 624 words, then a position line) is
% loaded into zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(92, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(92, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

% published table: row k = alpha_t,t ; alpha_t,t-1 ; alpha_t,t-2 ; alpha_t,0 ; alpha_t
fid = fopen('table2.csv'); fgetl(fid);
pub = zeros(5, 24);
for k = 1:5
  ln = fgetl(fid);
  j = strfind(ln, '",');
  pub(k, :) = str2double(strsplit(ln(j + 2:end), ','));
end
fclose(fid);

% row, first hour, last hour, a, b      (stream position of hour 1 of row k is 23*(k-1), 0-based)
B = [1  1 12 12.979  2.235;
     1 13 23 12.975  2.236;
     2  1 12  1.734  0.892;
     2 13 23  1.733  0.894;
     3  1 23 -13.505 2.236;
     4  2 23  8.178  1.732];
skip = [4 1; 4 14];                 % alpha_t,0 hours 1 and 14: not reproduced
swap = containers.Map({'4_17', '4_18'}, {18, 17});

ok = 0; n = 0;
for r = 1:size(B, 1)
  k = B(r, 1);
  for h = B(r, 2):B(r, 3)
    if any(skip(:, 1) == k & skip(:, 2) == h), continue; end
    slot = h;
    key = sprintf('%d_%d', k, h);
    if isKey(swap, key), slot = swap(key); end
    g = B(r, 4) + B(r, 5) * z(23 * (k - 1) + slot);
    n = n + 1;
    if abs(pub(k, h) - g) <= 0.005 + 1e-9, ok = ok + 1; end
  end
end
printf('%d of %d claimed cells reproduced.\n', ok, n);
if ok ~= n, exit(1); end
