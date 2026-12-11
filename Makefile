GITHUB_USERNAME ?= kaveks
GH_TOKEN       ?=
BRANCH         ?= main

.PHONY: install generate generate-graph generate-stats install&generate push sync

install&generate: install generate

install:
	pip install -r requirements.txt

generate-graph:
	python3 generate_contributions.py $(GITHUB_USERNAME) $(GH_TOKEN)

generate-stats:
	python3 generate_stats.py $(GITHUB_USERNAME) $(GH_TOKEN)

generate: generate-graph generate-stats

push:
	git rebase --abort 2>/dev/null || true
	git pull --rebase -X ours origin $(BRANCH)
	git push -u origin $(BRANCH)

sync: generate push