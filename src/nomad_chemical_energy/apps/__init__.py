from nomad.config.models.plugins import AppEntryPoint

from nomad_chemical_energy.apps.acmd_oer_app import acmd_oer_app
from nomad_chemical_energy.apps.acmd_sample_app import acmd_sample_app
from nomad_chemical_energy.apps.amcc_reproducibility_app import amcc_reproducibility_app
from nomad_chemical_energy.apps.amne_sample_app import amne_sample_app
from nomad_chemical_energy.apps.catlab_combinatorial_app import catlab_combinatorial_app
from nomad_chemical_energy.apps.catlab_pixel_app import catlab_pixel_app
from nomad_chemical_energy.apps.documentation_tools_app import documentation_tools_app
from nomad_chemical_energy.apps.eln_app import eln_app
from nomad_chemical_energy.apps.necc_compare_app import necc_compare_app
from nomad_chemical_energy.apps.necc_find_app import necc_find_experiments_app
from nomad_chemical_energy.apps.nome_oer_cp_app import nome_oer_cp_app
from nomad_chemical_energy.apps.voila_finder_app import voila_finder_app

documentation_tools_app = AppEntryPoint(
    name='docutools',
    description='Search and find your documentation tools.',
    app=documentation_tools_app,
)

eln_app = AppEntryPoint(
    name='eln',
    description='Search your experimental data',
    app=eln_app,
)

voila_finder_app = AppEntryPoint(
    name='voila',
    description='Find and launch your Voila Tools.',
    app=voila_finder_app,
)

amne_sample_app = AppEntryPoint(
    name='ExploreAMNESample',
    description='Search and find your AMNE samples.',
    app=amne_sample_app,
)

nome_oer_cp_analysis_app = AppEntryPoint(
    name='ExploreOERCP',
    description='Provides filters to explore OER CP entries of the NOME group.',
    app=nome_oer_cp_app,
)

acmd_oer_app = AppEntryPoint(
    name='ExploreOER',
    description='Provides filters to explore OER analysis entries of the ACMD group.',
    app=acmd_oer_app,
)

acmd_sample_app = AppEntryPoint(
    name='ExploreACMDSample',
    description='Search and find your ACMD samples.',
    app=acmd_sample_app,
)

amcc_reproducibility_app = AppEntryPoint(
    name='ExploreReproducibility',
    description='Provides filters to explore entries of the reproducibility study.',
    app=amcc_reproducibility_app,
)

catlab_combinatorial_library_app = AppEntryPoint(
    name='Combinatorial Samples',
    description='Provides filters to investigate combinatorial libraries.',
    app=catlab_combinatorial_app,
)

catlab_pixel_app = AppEntryPoint(
    name='Combinatorial Catalysis Libraries composition',
    description='Provides filters to investigate combinatorial library pixels.',
    app=catlab_pixel_app,
)

necc_find_app = AppEntryPoint(
    name='FindNECCExperiments',
    description='Provides filters to quickly find NECC experiment entries.',
    app=necc_find_experiments_app,
)

necc_compare_app = AppEntryPoint(
    name='CompareNECCExperiments',
    description='Compare and filter experimental NECC data.',
    app=necc_compare_app,
)
