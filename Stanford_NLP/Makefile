# Stanford NLP (Jurafsky & Manning) — bài tập lập trình
#
#   make            hiện trợ giúp
#   make pa1        chạy harness của một bài
#   make test       chạy toàn bộ unit test
#   make status     bảng tiến độ 8 bài
#   make clean      xoá file tạm

PY := python3
PAS := pa1_spamlord pa2_autocorrect pa3_sentiment pa4_ner pa5_pcfg pa6_cky pa7_ir pa8_qa

.PHONY: help all test status clean lint $(PAS) pa1 pa2 pa3 pa4 pa5 pa6 pa7 pa8

help:
	@echo ""
	@echo "  Stanford NLP — bài tập lập trình"
	@echo "  ─────────────────────────────────────────────────────────────"
	@echo "  make pa1    Spamlord        regex trích email / số điện thoại"
	@echo "  make pa2    Autocorrect     4 language model + noisy channel"
	@echo "  make pa3    Sentiment       Naive Bayes + 10-fold CV"
	@echo "  make pa4    NER             MEMM + feature engineering"
	@echo "  make pa5    PCFG            viết grammar tay + perplexity"
	@echo "  make pa6    CKY             cài parser CKY"
	@echo "  make pa7    IR              inverted index + tf-idf + cosine"
	@echo "  make pa8    Jeopardy        relation extraction + QA"
	@echo ""
	@echo "  make test       chạy toàn bộ unit test"
	@echo "  make status     bảng tiến độ 8 bài"
	@echo "  make clean      xoá __pycache__ và file tạm"
	@echo ""

pa1: ; @cd pa1_spamlord    && $(PY) evaluate.py
pa2: ; @cd pa2_autocorrect && $(PY) evaluate.py
pa3: ; @cd pa3_sentiment   && $(PY) evaluate.py --both
pa4: ; @cd pa4_ner         && $(PY) evaluate.py --quiet --greedy
pa5: ; @cd pa5_pcfg        && $(PY) pcfg_tool.py parse data/dev.sen S1.gr S2.gr Vocab.gr
pa6: ; @cd pa6_cky         && $(PY) evaluate.py --data miniTest
pa7: ; @cd pa7_ir          && $(PY) evaluate.py
pa8: ; @cd pa8_qa          && $(PY) evaluate.py

# Chạy hết — không dừng khi một bài chưa cài xong
all:
	@for pa in 1 2 3 4 5 6 7 8; do \
		echo ""; echo "######## PA$$pa ########"; \
		$(MAKE) --no-print-directory pa$$pa || true; \
	done

test:
	@$(PY) -m pytest tests $(addsuffix /tests,$(PAS)) -q

status:
	@$(PY) tools/status.py

lint:
	@$(PY) -m pyflakes common $(PAS) 2>/dev/null || echo "(cài pyflakes để dùng: pip install pyflakes)"

clean:
	@find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
	@find . -name '*.pyc' -delete 2>/dev/null || true
	@find . -name '.pytest_cache' -type d -exec rm -rf {} + 2>/dev/null || true
	@echo "đã dọn."
