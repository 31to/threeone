Galmuri11-subset.woff2
======================

- 원본: Galmuri11 (비트맵 풍 한글 폰트, 제작 quiple)
  https://github.com/quiple/galmuri
- 라이선스: SIL Open Font License 1.1 (OFL) — 웹폰트로 쓰고 일부 글자만 남겨 다시 배포하는 것이 허용됩니다.
- 이 파일은 game.html(오락실)의 게임기 액정·탭·작은 라벨에 쓰는 글자만 남긴 서브셋입니다
  (약 13KB, 원본 5.3MB). 원본 글꼴 이름은 그대로 두고 글자만 덜어냈습니다.
- 2026-12-18 v.아케이드1218-3: game.html에 나오는 글자를 **전부** 포함하도록 다시 만들었습니다.
  이전 5KB 서브셋에는 '다', '케', '이', '드', '영', '업' 등이 빠져 있어 그 글자만
  시스템 글꼴로 폴백되며 높낮이·굵기가 들쭉날쭉해 보였습니다.
- 이제 서브셋에 없는 글자는 이모지(🚩🎁 등)뿐이고, 이모지는 원래대로 시스템 이모지 글꼴로 표시됩니다.
- 다시 만들 때:
  python3 -m fontTools.subset Galmuri11.ttf --text-file=<game.html의 글자 목록> \
      --flavor=woff2 --output-file=Galmuri11-subset.woff2 --layout-features='' --no-hinting
- 만든 날: 2026-12-18
