################################################################################
#
# The Buildroot manual
#
################################################################################

MANUAL_SRC_DIR = $(TOPDIR)/docs/manual
MANUAL_BUILD_DIR = $(BUILD_DIR)/docs/manual
MANUAL_OUTPUT_DIR = $(O)/docs/manual
MANUAL_SPHINX = sphinx-build -q -d $(MANUAL_BUILD_DIR)/doctrees/$@

.PHONY: manual-check-dependencies
manual-check-dependencies:
	$(Q)if ! sphinx-build --version >/dev/null 2>&1; then \
		echo "You need Sphinx on your host to generate the manual," \
			"see docs/manual/requirements.txt"; \
		exit 1; \
	fi

# One page per chapter, with a sidebar
.PHONY: manual-html manual-split-html
manual-html manual-split-html: manual-check-dependencies
	@$(call MESSAGE,"Generating HTML manual")
	$(Q)$(MANUAL_SPHINX) -b html $(MANUAL_SRC_DIR) $(MANUAL_OUTPUT_DIR)/html

.PHONY: manual-text
manual-text: manual-check-dependencies
	@$(call MESSAGE,"Generating text manual")
	$(Q)$(MANUAL_SPHINX) -b text -t single $(MANUAL_SRC_DIR) $(MANUAL_BUILD_DIR)/text
	$(Q)mkdir -p $(MANUAL_OUTPUT_DIR)
	$(Q)cp $(MANUAL_BUILD_DIR)/text/index.txt $(MANUAL_OUTPUT_DIR)/manual.text

.PHONY: manual-epub
manual-epub: manual-check-dependencies
	@$(call MESSAGE,"Generating ePub manual")
	$(Q)$(MANUAL_SPHINX) -b epub $(MANUAL_SRC_DIR) $(MANUAL_BUILD_DIR)/epub
	$(Q)mkdir -p $(MANUAL_OUTPUT_DIR)
	$(Q)cp $(MANUAL_BUILD_DIR)/epub/manual.epub $(MANUAL_OUTPUT_DIR)/manual.epub

# Needs LaTeX and latexmk on the host
.PHONY: manual-pdf
manual-pdf: manual-check-dependencies
	@$(call MESSAGE,"Generating PDF manual")
	$(Q)$(MANUAL_SPHINX) -b latex $(MANUAL_SRC_DIR) $(MANUAL_BUILD_DIR)/latex
	$(Q)$(MAKE1) -C $(MANUAL_BUILD_DIR)/latex LATEXMKOPTS=-silent all-pdf
	$(Q)mkdir -p $(MANUAL_OUTPUT_DIR)
	$(Q)cp $(MANUAL_BUILD_DIR)/latex/manual.pdf $(MANUAL_OUTPUT_DIR)/manual.pdf

.PHONY: manual
manual: manual-html manual-text manual-pdf manual-epub

.PHONY: manual-clean
manual-clean:
	$(Q)rm -rf $(MANUAL_BUILD_DIR) $(MANUAL_OUTPUT_DIR)

clean: manual-clean
