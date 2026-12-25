# 2026-12-25: the Retro Diffusion list is read; 1.46.1 to 1.48.1

- All eight posts and the public tool pages are read in full; what came of each is in
  ai-docs/notes/2026-12-24-retro-diffusion-reading-list.md, the open ideas in the harvest note beside it.
- 1.46.1 block colour, 1.47.0 painted checkerboard, 1.48.0 `palette --reduce cluster`, 1.48.1 second look in `snap`.
- 1.48.1 came from writing the wiki example: a simple drawn sprite failed at once, although 2,924 benchmark images did
  not show the fault. All benchmark pictures are full of detail. Try a new detector on a few plain drawings too.
- The first form of that fix halved a real render with 29 px cells. test_real_model_render_comes_back_exactly caught it.
- The review server refused saves that arrive together (request queue of 5); it is 128 since 1.46.0.
- The check program 2026-10-24-wiki-verify hung for over four minutes with both 1.45.0 and 1.48.0, cause unknown. Its
  `snap`, `bg` and `make` examples were run by hand and give the same output in both versions.
