.PHONY: all clean

XELATEX = xelatex -interaction=nonstopmode

all: main.pdf

main.pdf: main.tex references.bib generated/table_dataset.tex generated/table_main.tex
	$(XELATEX) main.tex
	bibtex main || true
	$(XELATEX) main.tex
	$(XELATEX) main.tex

clean:
	rm -f *.aux *.bbl *.blg *.log *.out *.toc *.fls *.fdb_latexmk
