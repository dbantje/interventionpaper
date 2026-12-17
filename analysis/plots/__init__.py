"""One module per figure; each defines make(version) -> (fig, tables). See plot.py."""
import importlib

# figure name (= module name = figure file name) per group, in the order of the former notebooks
GROUPS = {
    "main": ["main_fig1_stemplot", "main_fig2_endpoint_overview", "main_fig3_waterfall_interventions",
             "main_fig2_endpoint_overview_reversed", "main_fig3_waterfall_interventions_reversed"],
    "ed": ["ED_natural_resources", "ED_metal_extraction", "ED_midpoints_human_health",
           "ED_midpoints_ecosystem_quality"],
    "si": ["SI_midpoint_endpoint_mapping", "SI_midpoint_endpoint_mapping_faded",
           "SI_midpoint_endpoint_mapping_faded_lt",
           "SI_midpoint_endpoint_mapping_faded_lt_split",
           "SI_waterfall_forward", "SI_waterfall_backward", "SI_endpoint_overview_uptake",
           "SI_midpoints_human_health_uptake", "SI_midpoints_ecosystem_quality_uptake",
           "SI_regional_human_health", "SI_regional_ecosystem_quality",
           "SI_remind_drivers",
           "SI_remind_emissions_warming", "SI_remind_final_energy", "SI_remind_primary_energy",
           "SI_remind_PE_difference", "SI_remind_biomass"],
}
FIGURES = [name for names in GROUPS.values() for name in names]


def load(name):
    if name not in FIGURES:
        raise KeyError(f"Unknown figure {name}. Available: {FIGURES}")
    return importlib.import_module(f"plots.{name}")
