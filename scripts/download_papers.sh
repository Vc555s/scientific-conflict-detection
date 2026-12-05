#!/usr/bin/env bash
# Download the exact PDF versions of all six papers into papers/ (not committed to git).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p papers
download() { echo "-> papers/$1"; curl -fsSL -A "Mozilla/5.0" -o "papers/$1" "$2"; }
download pair1_paper_a_li2023_emotionprompt_v7.pdf      https://arxiv.org/pdf/2307.11760v7
download pair1_paper_b_vaugrante2025_tmlr.pdf           https://openreview.net/pdf/a96978ccfdb28dfe58c75739add6eb0bb0a3beed.pdf
download pair2_paper_a_xu2024_retrieval_long_ctx_v2.pdf https://arxiv.org/pdf/2310.03025v2
download pair2_paper_b_li2024_rag_or_lc_emnlp.pdf       https://aclanthology.org/2024.emnlp-industry.66.pdf
download pair3_paper_a_yang2024_swe_agent_v3.pdf        https://arxiv.org/pdf/2405.15793v3
download pair3_paper_b_aleithan2024_swe_bench_plus_v2.pdf https://arxiv.org/pdf/2410.06992v2
echo "Done. Optional: python scripts/scan_hidden.py papers/*.pdf"
