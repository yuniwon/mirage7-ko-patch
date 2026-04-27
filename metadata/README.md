# Metadata

이 폴더는 원문 전체가 아니라 추출 위치와 자산 구조를 설명하는 메타데이터만 보관한다.

- `summary.json`: 추출 개요
- `textasset_manifest.tsv`: TextAsset 이름, 언어, 카테고리, 원본 번들명
- `textasset_manifest.json`: TSV와 같은 내용의 JSON
- `textasset_duplicates.json`: 동일 TextAsset이 들어 있는 번들 목록

영어 원문 전체가 들어 있는 `english_segments.tsv`와 `textassets/ENG/*.txt`는 커밋하지 않는다.
