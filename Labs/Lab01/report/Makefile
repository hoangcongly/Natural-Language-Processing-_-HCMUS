# Biên dịch:  make          -> main.pdf (báo cáo đầy đủ) + summary.pdf (tóm tắt 1 trang A4)
#             make submit   -> chép summary.pdf sang ../submission/
# (cần XeLaTeX + gói xeCJK; font Hán Nôm nằm trong ./fonts)
MAIN = main
SUMMARY = summary
XELATEX = xelatex -interaction=nonstopmode -halt-on-error

all: $(MAIN).pdf $(SUMMARY).pdf

$(MAIN).pdf: $(MAIN).tex info.tex hcmus-report.sty content/*.tex generated/*.tex ref/ref.bib
	$(XELATEX) $(MAIN)
	bibtex $(MAIN)
	$(XELATEX) $(MAIN)
	$(XELATEX) $(MAIN)

$(SUMMARY).pdf: $(SUMMARY).tex info.tex hcmus-report.sty generated/*.tex
	$(XELATEX) $(SUMMARY)

submit: $(SUMMARY).pdf
	cp $(SUMMARY).pdf ../submission/summary.pdf

clean:
	rm -f *.aux *.log *.out *.toc *.lof *.lot *.bbl *.blg

.PHONY: all submit clean
