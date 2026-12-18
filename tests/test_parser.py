import os

import pandas as pd
import pytest
from nomad.client import normalize_all, parse


@pytest.fixture(
    params=[
        '20230223_080542_NiOx_MW_Co10_1_1_Co_001_0_merged.dat',
        '20230224_011729_Co3O4_ref_tm_001_0_merged.dat',
        '230531-CA-test2.DTA',
        '3stepCACA.DTA',
        'calib_30min_0.1ppm.ABS',
        'CE-NOME_FrJo_240815_0001.0 H2O Au000001.txt',
        'CE-NOME_MiGo_240429_0001.SA_5_MM.csv',
        'chi_chronoamperometry.bin',
        'chi_chronoamperometry.txt',
        'chi_chronopotentiometry.bin',
        'chi_chronopotentiometry.txt',
        'chi_cyclic_voltammetry.bin',
        'chi_impedance.bin',
        'chi_linear_sweep_voltammetry.bin',
        'CHRONOA.DTA',
        'CHRONOP.DTA',
        'CV__#3.DTA',
        'CVCA.DTA',
        'CVCAHintereinander_Pos1.DTA',
        'CVCP.DTA',
        'CVCPHintereinander_pos2.DTA',
        'CV.DTA',
        'EISPOT.DTA',
        'LSG.DTA',
        'LSVCA.DTA',
        'LSV.DTA',
        'necc_test_no_properties.xlsx',
        '20260227_necc_ec_gc_template.xlsx',
        'NOME_RRDE_CVCA.DTA',
        'OCP.DTA',
        'P-O2D109.pump.csv',
        'test1234.test2.txt',
        'test1234.test.txt',
        'test double PTFETape 3 100724000001.txt',
        'testO2.oxy.xlsx',
        'acmd_labview_metadata.tdms',
        'xas_kmc3_example.001',
        'xas_kmc3_new_header.0003',
        'kmc3_biologic_CA_example.mpr',
        'pt-wire-cv-.isc',
        '22-cp-1700mv-10min.isw',
        '21-cp-625ma-5min.isw',
        '25-currentscan3.isw',
        'geis-100ma.ism',
        '02_peis_ocv.ism',
        'palmsens_ca.pssession',
        '04_N2_CV_50mV.pssession',
        '05_N2_CP_10mAcm2_24h.pssession',
        '05_N2_LSV_10mV_1600rpm.pssession',
        '11_PEIS_700mV.pssession',
    ]
)
def parsed_archive(request):
    """
    Sets up data for testing and cleans up after the test.
    """
    rel_file = os.path.join('tests', 'data', request.param)
    file_archive = parse(rel_file)[0]
    measurement = os.path.join('tests', 'data', request.param + '.archive.json')
    assert file_archive.data.activity
    archive_json = ''
    for file in os.listdir(os.path.join('tests/data')):
        if 'archive.json' not in file or request.param.replace('#', 'run') not in file:
            continue
        archive_json = file
        measurement = os.path.join('tests', 'data', archive_json)
        measurement_archive = parse(measurement)[0]

        if os.path.exists(measurement):
            os.remove(measurement)
    print(measurement_archive)
    yield measurement_archive

    assert archive_json


def test_nome_ocp_parser():
    file = 'ref_calibration.DTA'
    archive = get_archive(file)
    assert archive.data
    assert 'Open' in str(archive.data.m_def)
    assert len(archive.data.figures) == 1


def test_normalize_all(parsed_archive):
    normalize_all(parsed_archive)


def get_archive(file_base):
    file_name = os.path.join('tests', 'data', file_base)
    parse(file_name)[0]
    for file in os.listdir(os.path.join('tests/data')):
        if 'archive.json' not in file or file_base.replace('#', 'run') not in file:
            continue
        measurement = os.path.join('tests', 'data', file)
        measurement_archive = parse(measurement)[0]

        if os.path.exists(measurement):
            os.remove(measurement)
        break
    normalize_all(measurement_archive)
    return measurement_archive


def get_multiple_archives(file_base):
    file_name = os.path.join('tests', 'data', file_base)
    parse(file_name)[0]
    measurement_archive_list = []
    for file in os.listdir(os.path.join('tests/data')):
        if 'archive.json' not in file or file_base.replace('#', 'run') not in file:
            continue
        measurement = os.path.join('tests', 'data', file)
        measurement_archive = parse(measurement)[0]
        if os.path.exists(measurement):
            os.remove(measurement)
            measurement_archive_list.append(measurement_archive)
            normalize_all(measurement_archive)
    return measurement_archive_list


def test_biologic_eclab_constC_parser():
    file = 'acmd_CstC.mpr'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.properties
    assert archive.data.properties.lower_limit_potential.magnitude == -2.5
    assert round(archive.data.voltage[0].magnitude, 4) == 0.0028
    assert (
        round(archive.data.setup_parameters.active_material_mass.magnitude, 3) == 0.001
    )
    assert len(archive.data.figures) == 3


def test_biologic_eclab_constV_parser():
    file = 'acmd_CstV.mpr'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.properties
    assert archive.data.properties.sample_period.magnitude == 5
    assert round(archive.data.voltage[0].magnitude, 5) == 0.00012
    assert (
        round(archive.data.setup_parameters.active_material_mass.magnitude, 3) == 0.001
    )
    assert len(archive.data.figures) == 5


def test_biologic_eclab_GEIS_parser():
    file = 'acmd_GEIS.mpr'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.description == 'abc'
    assert archive.data.measurements
    assert len(archive.data.measurements) == 3
    assert archive.data.measurements[0].initial_frequency.magnitude == 1000
    assert round(archive.data.measurements[0].data.z_real[0].magnitude, 3) == 1488.236
    assert (
        round(archive.data.setup_parameters.active_material_mass.magnitude, 3) == 0.001
    )
    assert len(archive.data.figures) == 2
    assert len(archive.data.measurements[0].data.figures) == 5


def test_biologic_eclab_LSV_parser():
    file = 'acmd_LSV.mpr'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.properties
    assert archive.data.properties.final_potential.magnitude == 1
    assert round(archive.data.voltage[0].magnitude, 4) == -0.0001
    assert (
        round(archive.data.setup_parameters.active_material_mass.magnitude, 3) == 0.001
    )
    assert len(archive.data.figures) == 7


def test_biologic_eclab_PEIS_parser():
    file = 'acmd_PEIS.mpr'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.description == 'abc'
    assert archive.data.measurements
    assert len(archive.data.measurements) == 3
    assert archive.data.measurements[0].dc_voltage.magnitude == 0.25
    assert round(archive.data.measurements[0].data.z_real[0].magnitude, 3) == 1489.251
    assert (
        round(archive.data.setup_parameters.active_material_mass.magnitude, 3) == 0.001
    )
    assert len(archive.data.figures) == 2
    assert len(archive.data.measurements[0].data.figures) == 5


def test_gamry_EIS_parser():
    file = 'EISPOT.DTA'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.properties
    assert archive.data.frequency[0]
    assert archive.data.z_real[0]
    assert archive.data.atmosphere[0].temperature.magnitude == 25
    assert archive.data.properties.initial_frequency.magnitude == 2 * 1e6
    assert len(archive.data.figures) == 7


def test_gamry_CV_parser():
    file = 'CV.DTA'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.properties
    assert archive.data.cycles[0].voltage[0]
    assert archive.data.atmosphere[0].temperature.magnitude == 25
    assert archive.data.properties.limit_potential_1.magnitude == 0.5
    assert len(archive.data.figures) == 2
    assert len(archive.data.cycles[0].figures) == 3


def test_gamry_RRDE_parser():
    file = 'NOME_RRDE_CVCA.DTA'
    rrde_archives = get_multiple_archives(file)
    assert len(rrde_archives) == 2
    if rrde_archives[0].data.method == 'Chronoamperometry':
        ca_archive, cv_archive = rrde_archives
    else:
        cv_archive, ca_archive = rrde_archives
    assert ca_archive.data
    assert ca_archive.data.method == 'Chronoamperometry'
    assert ca_archive.data.function == 'Generator'
    assert round(ca_archive.data.current[-1].magnitude, 4) == -0.0028
    assert len(ca_archive.data.figures) == 3
    assert cv_archive.data
    assert cv_archive.data.properties
    assert cv_archive.data.method == 'Cyclic Voltammetry'
    assert cv_archive.data.function == 'Detector'
    assert cv_archive.data.cycles[0].voltage[0]
    assert cv_archive.data.cycles[-1].time[-1].magnitude == 59.4007
    assert cv_archive.data.atmosphere[0].temperature.magnitude == 25
    assert cv_archive.data.properties.limit_potential_1.magnitude == -1.0402
    assert len(cv_archive.data.figures) == 2
    assert len(cv_archive.data.cycles[0].figures) == 3


def test_kmc3_parser():
    file = 'xas_kmc3_example.001'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.sdd_parameters
    assert round(archive.data.energy[0].magnitude, 4) == 6.4140
    assert len(archive.data.sdd_parameters[0].fluo) == 526
    assert round(archive.data.sdd_parameters[1].slope, 4) == 0.9958
    assert len(archive.data.figures) == 3  # check content of plots
    assert len(archive.data.sdd_parameters[0].figures) == 1


def test_kmc3_parser_new_header():
    file = 'xas_kmc3_new_header.0003'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.sdd_parameters
    assert archive.data.energy[0].magnitude == 8.18551
    assert len(archive.data.sdd_parameters[0].fluo) == 483
    assert round(archive.data.sdd_parameters[1].slope, 5) == 1.00108
    assert archive.data.quality_annotation == 'ICR within specified bounds'
    assert (
        len(archive.data.figures) == 4
    )  # check if "seconds" is really the correct plot
    assert len(archive.data.sdd_parameters[0].figures) == 1


def test_kmc3_insitu_biologic_parser():
    file = 'kmc3_biologic_CA_example.mpr'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.properties
    assert len(archive.data.time) == 600
    assert round(archive.data.current[0].magnitude, 5) == -1.84409
    assert round(archive.data.voltage[2].magnitude, 5) == -0.44958
    assert len(archive.data.figures) == 5


def test_acmd_metadata_excel_parser():
    file = 'acmd_metadata_example.xlsx'
    archive_list = get_multiple_archives(file)
    assert len(archive_list) == 3


@pytest.fixture
def get_archives():
    def _get_archives(file):
        archive_list = get_multiple_archives(file)
        suffix_map = {
            '_reference_electrode.archive.json': 'reference_electrode',
            '_sample.archive.json': 'sample',
            '_setup.archive.json': 'setup_electrolyte',
        }
        result = {}
        for archive in archive_list:
            for suffix, key in suffix_map.items():
                if archive.metadata.mainfile.endswith(suffix):
                    result[key] = archive
                    break
            else:
                pytest.fail(f'Unexpected archive: {archive.metadata.mainfile}')
        return result

    return _get_archives


def test_acmd_metadata_excel_3_electrode_parser(get_archives):
    file = 'acmd_metadata_3_electrode.xlsx'
    archives = get_archives(file)
    assert len(archives) == 3
    reference_electrode_archive = archives['reference_electrode']
    sample_archive = archives['sample']
    setup_electrolyte_archive = archives['setup_electrolyte']
    assert reference_electrode_archive.data.name == 'Hg/HgO'
    assert (
        reference_electrode_archive.data.standard_potential.to('V').magnitude == 0.0983
    )
    assert reference_electrode_archive.data.temperature.to('°C').magnitude == 23
    assert sample_archive.data.name == 'Nickel Cobaltite@10%V2C composite'
    assert sample_archive.data.preparation_date == pd.Timestamp('2025-09-01', tz='UTC')
    assert sample_archive.data.origin == 'Mehmet Turan Görüryilmaz'
    assert sample_archive.data.active_area.to('cm²').magnitude == 1
    assert sample_archive.data.drying_temperature.to('°C').magnitude == 95
    assert len(sample_archive.data.components) == 2
    assert sample_archive.data.components[0].name == 'NiCo2O4'
    assert sample_archive.data.components[0].mass.to('mg').magnitude == 3
    assert sample_archive.data.components[1].name == 'V2C'
    assert sample_archive.data.substrate.substrate_type == 'Ni felt'
    assert (
        sample_archive.data.substrate.substrate_cleaning
        == '15 min in ethanol, followed by 15 mins in DI water, in ultrasonic bath'
    )
    assert (
        sample_archive.data.deposition.catalyst_layer_deposition_method
        == 'spray coating'
    )
    assert sample_archive.data.deposition.deposition_volume.to('µL').magnitude == 1000
    assert sample_archive.data.deposition.catalyst_loading.to('mg/cm²').magnitude == 1
    assert sample_archive.data.deposition.binder == 'Nafion (5wt%)'
    assert (
        sample_archive.data.deposition.description
        == 'Total mass of hybrid catalyst on electrode after drying: 1.0mg <br><br>Spray coating on 95 C hot plate'
    )
    assert len(sample_archive.data.deposition.ink_composition) == 3
    assert sample_archive.data.deposition.ink_composition[0].type == 'ethanol'
    assert (
        sample_archive.data.deposition.ink_composition[0].volume.to('mL').magnitude
        == 0.796
    )
    assert sample_archive.data.deposition.ink_composition[1].type == 'UP Water'
    assert (
        sample_archive.data.deposition.ink_composition[1].volume.to('mL').magnitude
        == 0.2
    )
    assert sample_archive.data.deposition.ink_composition[2].type == 'Nafion'
    assert (
        sample_archive.data.deposition.ink_composition[2].volume.to('mL').magnitude
        == 0.04
    )
    assert (
        'electrochemical_setup_and_electrolyte' in setup_electrolyte_archive.data.name
    )
    assert setup_electrolyte_archive.data.origin == 'Mehmet Turan Görüryilmaz'
    assert setup_electrolyte_archive.data.setup == '3electrode'
    assert setup_electrolyte_archive.data.reference_electrode is not None
    assert setup_electrolyte_archive.data.ir_compensation == 1
    assert setup_electrolyte_archive.data.environment.ph_value == 14
    assert setup_electrolyte_archive.data.environment.solvent.name == 'H2O'
    assert (
        setup_electrolyte_archive.data.environment.purging.temperature.to(
            '°C'
        ).magnitude
        == 23
    )
    assert (
        setup_electrolyte_archive.data.environment.purging.time.to('minute').magnitude
        == 30
    )
    assert setup_electrolyte_archive.data.environment.purging.gas.name == 'N2'
    assert len(setup_electrolyte_archive.data.environment.substances) == 1
    assert setup_electrolyte_archive.data.environment.substances[0].name == 'KOH'
    assert (
        setup_electrolyte_archive.data.environment.substances[0]
        .concentration_mmol_per_l.to('mol/L')
        .magnitude
        == 1
    )


def test_acmd_metadata_excel_RDE_parser(get_archives):
    file = 'acmd_metadata_RDE.xlsx'
    archives = get_archives(file)
    assert len(archives) == 3
    reference_electrode_archive = archives['reference_electrode']
    sample_archive = archives['sample']
    setup_electrolyte_archive = archives['setup_electrolyte']
    assert reference_electrode_archive.data.name == 'RHE'
    assert reference_electrode_archive.data.standard_potential.to('V').magnitude == 0
    assert reference_electrode_archive.data.temperature.to('°C').magnitude == 23
    assert sample_archive.data.name == 'Pt/75%C+25%Ti3C2'
    assert sample_archive.data.preparation_date == pd.Timestamp('2025-09-01', tz='UTC')
    assert sample_archive.data.origin == 'Mehmet Turan Görüryilmaz'
    assert sample_archive.data.active_area.to('cm²').magnitude == 0.076
    assert sample_archive.data.drying_temperature.to('°C').magnitude == 23
    assert len(sample_archive.data.components) == 3
    assert sample_archive.data.components[0].name == 'Pt'
    assert sample_archive.data.components[0].mass.to('mg').magnitude == 5
    assert sample_archive.data.components[-1].name == 'Ti3C2'
    assert sample_archive.data.substrate.substrate_type == 'Glassy carbon'
    assert (
        sample_archive.data.substrate.substrate_cleaning
        == '3 μm alumina slurry on polishing cloth'
    )
    assert (
        sample_archive.data.deposition.catalyst_layer_deposition_method == 'drop cast'
    )
    assert sample_archive.data.deposition.deposition_volume.to('µL').magnitude == 1.5
    assert (
        sample_archive.data.deposition.catalyst_loading.to('mg/cm²').magnitude == 0.197
    )
    assert sample_archive.data.deposition.binder == 'Nafion (5wt%)'
    assert (
        sample_archive.data.deposition.description
        == 'Samples are dried on RDE tips at room temperature while rotating at 700 rpm'
    )
    assert len(sample_archive.data.deposition.ink_composition) == 3
    assert sample_archive.data.deposition.ink_composition[0].type == 'ethanol'
    assert (
        sample_archive.data.deposition.ink_composition[0].volume.to('mL').magnitude
        == 0.2375
    )
    assert sample_archive.data.deposition.ink_composition[1].type == 'UP Water'
    assert (
        sample_archive.data.deposition.ink_composition[1].volume.to('mL').magnitude
        == 0.2375
    )
    assert sample_archive.data.deposition.ink_composition[2].type == 'Nafion'
    assert (
        sample_archive.data.deposition.ink_composition[2].volume.to('mL').magnitude
        == 0.025
    )
    assert (
        'electrochemical_setup_and_electrolyte' in setup_electrolyte_archive.data.name
    )
    assert setup_electrolyte_archive.data.origin == 'Mehmet Turan Görüryilmaz'
    assert setup_electrolyte_archive.data.setup == 'RDE'
    assert setup_electrolyte_archive.data.reference_electrode is not None
    assert setup_electrolyte_archive.data.ir_compensation == 1
    assert setup_electrolyte_archive.data.environment.ph_value == 0
    assert setup_electrolyte_archive.data.environment.solvent.name == 'H2O'
    assert (
        setup_electrolyte_archive.data.environment.purging.temperature.to(
            '°C'
        ).magnitude
        == 23
    )
    assert (
        setup_electrolyte_archive.data.environment.purging.time.to('minute').magnitude
        == 30
    )
    assert (
        setup_electrolyte_archive.data.environment.purging.gas.name
        == 'N2 and O2 (measured in both, separate solutions for N2 and O2)'
    )
    assert len(setup_electrolyte_archive.data.environment.substances) == 1
    assert setup_electrolyte_archive.data.environment.substances[0].name == 'HClO4'
    assert (
        setup_electrolyte_archive.data.environment.substances[0]
        .concentration_mmol_per_l.to('mol/L')
        .magnitude
        == 0.1
    )


def test_acmd_metadata_excel_AEM_parser():
    file = 'acmd_metadata_AEM.xlsx'
    archive_list = get_multiple_archives(file)
    assert len(archive_list) == 1
    electrolyser_archive = archive_list[0]
    assert electrolyser_archive.data.name == 'Nickel Cobaltite'
    assert electrolyser_archive.data.cell_name == 'AEM_or_PEM'
    assert electrolyser_archive.data.datetime == pd.Timestamp('2025-11-12', tz='UTC')
    assert electrolyser_archive.data.torque.to('newton*m').magnitude == 5
    assert electrolyser_archive.data.flow_rate.to('mL/minute').magnitude == 25
    assert electrolyser_archive.data.membrane == 'PaperION™ A80'
    assert electrolyser_archive.data.system_temperature.to('°C').magnitude == 60
    assert electrolyser_archive.data.anode
    assert electrolyser_archive.data.anode.ionomer == 'Nafion (5wt%)'
    assert electrolyser_archive.data.anode.catalyst == 'Pt/C'
    assert electrolyser_archive.data.anode.gasket_thickness.to('mm').magnitude == 0.5
    assert electrolyser_archive.data.anode.gasket_material.name == 'EPDM'
    assert electrolyser_archive.data.anode.electrolyte.solvent.name == 'H2O'
    assert electrolyser_archive.data.anode.electrolyte.substances[0].name == 'KOH'
    assert (
        electrolyser_archive.data.anode.electrolyte.substances[0]
        .concentration_mmol_per_l.to('mol/L')
        .magnitude
        == 1
    )
    assert (
        electrolyser_archive.data.anode.substrate.substrate_type
        == 'Ni fibre felt, , , 500µm, BEKAERT, 2Ni18-050, , double'
    )
    assert (
        electrolyser_archive.data.anode.substrate.substrate_cleaning
        == '15 mins in ethanol followed by 15 min in DI water, ultrasonic bath'
    )
    assert (
        electrolyser_archive.data.anode.preparation_method.catalyst_layer_deposition_method
        == 'spray coating'
    )
    assert (
        electrolyser_archive.data.anode.preparation_method.catalyst_loading.to(
            'mg/cm²'
        ).magnitude
        == 1
    )
    assert electrolyser_archive.data.anode.preparation_method.binder == 'Nafion (5wt%)'
    assert (
        electrolyser_archive.data.anode.preparation_method.deposition_tool
        == 'Air brush'
    )
    assert len(electrolyser_archive.data.anode.preparation_method.ink_composition) == 3
    assert (
        electrolyser_archive.data.anode.preparation_method.ink_composition[0].type
        == 'IPA'
    )
    assert (
        electrolyser_archive.data.anode.preparation_method.ink_composition[0]
        .volume.to('mL')
        .magnitude
        == 0.796
    )
    assert (
        electrolyser_archive.data.anode.preparation_method.ink_composition[1].type
        == 'UP Water'
    )
    assert (
        electrolyser_archive.data.anode.preparation_method.ink_composition[1]
        .volume.to('mL')
        .magnitude
        == 0.2
    )
    assert (
        electrolyser_archive.data.anode.preparation_method.ink_composition[2].type
        == 'Nafion'
    )
    assert (
        electrolyser_archive.data.anode.preparation_method.ink_composition[2]
        .volume.to('mL')
        .magnitude
        == 0.04
    )
    assert (
        electrolyser_archive.data.anode.membrane == 'Nafion 115, 127µm, , , Nafion 115'
    )
    assert electrolyser_archive.data.cathode
    assert electrolyser_archive.data.cathode.ionomer == 'Nafion (5wt%)'
    assert electrolyser_archive.data.cathode.catalyst == 'NiCo2O4'
    assert electrolyser_archive.data.cathode.gasket_thickness.to('mm').magnitude == 0.5
    assert electrolyser_archive.data.cathode.gasket_material.name == 'EPDM'
    assert electrolyser_archive.data.cathode.electrolyte.solvent.name == 'H2O'
    assert electrolyser_archive.data.cathode.electrolyte.substances[0].name == 'KOH'
    assert (
        electrolyser_archive.data.cathode.electrolyte.substances[0]
        .concentration_mmol_per_l.to('mol/L')
        .magnitude
        == 1
    )
    assert (
        electrolyser_archive.data.cathode.substrate.substrate_type
        == 'Ni fibre felt, , , 500µm, BEKAERT, 2Ni18-050, , double'
    )
    assert (
        electrolyser_archive.data.cathode.substrate.substrate_cleaning
        == '15 mins in ethanol followed by 15 min in DI water, ultrasonic bath'
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.catalyst_layer_deposition_method
        == 'spray coating'
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.catalyst_loading.to(
            'mg/cm²'
        ).magnitude
        == 1
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.binder == 'Nafion (5wt%)'
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.deposition_tool
        == 'Air brush'
    )
    assert (
        len(electrolyser_archive.data.cathode.preparation_method.ink_composition) == 3
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.ink_composition[0].type
        == 'IPA'
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.ink_composition[0]
        .volume.to('mL')
        .magnitude
        == 0.796
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.ink_composition[1].type
        == 'UP Water'
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.ink_composition[1]
        .volume.to('mL')
        .magnitude
        == 0.2
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.ink_composition[2].type
        == 'Nafion'
    )
    assert (
        electrolyser_archive.data.cathode.preparation_method.ink_composition[2]
        .volume.to('mL')
        .magnitude
        == 0.04
    )
    assert (
        electrolyser_archive.data.cathode.membrane
        == ', 80µm, Piperion, Piperion-A80-HCO3'
    )


def test_acmd_metadata_excel_half_cell_parser():
    file = 'acmd_metadata_GDE_half_cell.xlsx'
    archive_list = get_multiple_archives(file)
    assert len(archive_list) == 1
    electrode_archive = archive_list[0]
    assert 'half-cell' in electrode_archive.data.name
    assert electrode_archive.data.datetime == pd.Timestamp('2025-09-01', tz='UTC')
    assert electrode_archive.data.ionomer == 'Nafion (5wt%)'
    assert (
        electrode_archive.data.description
        == 'Preparing Person: Mehmet Turan Görüryilmaz<br><br>Experimentalist: Mehmet Turan Görüryilmaz<br><br>iR compensation: 100.0%<br><br>Torque: None Nm <br><br>Gas flow O2: 200.0 ml/minute <br><br>'
    )
    assert len(electrode_archive.data.components) == 3
    assert electrode_archive.data.components[0].name == 'Pt'
    assert electrode_archive.data.components[0].mass.to('mg').magnitude == 2.75
    assert electrode_archive.data.components[-1].name == 'Ti3C2'
    assert electrode_archive.data.components[-1].mass_fraction == 0.25
    assert electrode_archive.data.electrolyte.ph_value == 0
    assert electrode_archive.data.electrolyte.solvent.name == 'H2O'
    assert (
        electrode_archive.data.electrolyte.purging.temperature.to('°C').magnitude == 23
    )
    assert electrode_archive.data.electrolyte.purging.time.to('minute').magnitude == 30
    assert electrode_archive.data.electrolyte.purging.gas.name == 'N2'
    assert len(electrode_archive.data.electrolyte.substances) == 1
    assert electrode_archive.data.electrolyte.substances[0].name == 'HClO4'
    assert (
        electrode_archive.data.electrolyte.substances[0]
        .concentration_mmol_per_l.to('mol/L')
        .magnitude
        == 1
    )
    assert (
        electrode_archive.data.substrate.substrate_type
        == 'Carbon Cloth, , , 410µm, Quintech, W1S1011, , '
    )
    assert electrode_archive.data.gasket_material.name == 'Silicon'
    assert (
        electrode_archive.data.preparation_method.catalyst_loading.to(
            'mg/cm²'
        ).magnitude
        == 1.1
    )
    assert electrode_archive.data.preparation_method.binder == 'Nafion (5wt%)'
    assert len(electrode_archive.data.preparation_method.ink_composition) == 3
    assert (
        electrode_archive.data.preparation_method.ink_composition[0].type == 'ethanol'
    )
    assert (
        electrode_archive.data.preparation_method.ink_composition[0]
        .volume.to('mL')
        .magnitude
        == 0.2375
    )
    assert (
        electrode_archive.data.preparation_method.ink_composition[1].type == 'UP Water'
    )
    assert (
        electrode_archive.data.preparation_method.ink_composition[1]
        .volume.to('mL')
        .magnitude
        == 0.2375
    )
    assert electrode_archive.data.preparation_method.ink_composition[2].type == 'Nafion'
    assert (
        electrode_archive.data.preparation_method.ink_composition[2]
        .volume.to('mL')
        .magnitude
        == 0.025
    )


def test_labview_acmd_parser():
    file = 'acmd_labview_metadata.tdms'
    archive = get_archive(file)
    assert archive.data
    assert len(archive.data.time) == 344
    assert archive.data.name == '20241202_091736_Softwaretest001_001'


def test_zahner_isw_ca_acmd_parser():
    file = '22-cp-1700mv-10min.isw'
    archive = get_archive(file)
    assert archive.data
    assert 'chronoamperometry' in str(archive.data.m_def).lower()
    assert len(archive.data.time) == 601
    assert len(archive.data.figures) == 2  # no charge or current density


def test_zahner_isw_cp_acmd_parser():
    file = '21-cp-625ma-5min.isw'
    archive = get_archive(file)
    assert archive.data
    assert 'chronopotentiometry' in str(archive.data.m_def).lower()
    assert len(archive.data.time) == 301
    assert len(archive.data.figures) == 2  # no charge or current_density


def test_zahner_isw_gds_acmd_parser():
    file = '25-currentscan3.isw'
    archive = get_archive(file)
    assert archive.data
    assert 'galvanodynamicsweep' in str(archive.data.m_def).lower()
    assert len(archive.data.time) == 282
    assert len(archive.data.figures) == 3  # no current_density (no sample area)


def test_zahner_ism_geis_acmd_parser():
    file = 'geis-100ma.ism'
    archive = get_archive(file)
    assert archive.data
    assert 'geis' in str(archive.data.m_def).lower()
    assert len(archive.data.measurements[0].data.frequency) == 33
    assert len(archive.data.figures) == 2
    assert len(archive.data.measurements[0].data.figures) == 5


def test_zahner_ism_peis_acmd_parser():
    file = '02_peis_ocv.ism'
    archive = get_archive(file)
    assert archive.data
    assert 'peis' in str(archive.data.m_def).lower()
    assert len(archive.data.measurements[0].data.frequency) == 66
    assert len(archive.data.figures) == 2
    assert len(archive.data.measurements[0].data.figures) == 5


def test_zahner_isc_cv_acmd_parser():
    file = 'pt-wire-cv-.isc'
    archive = get_archive(file)
    assert archive.data
    assert 'cyclicvolt' in str(archive.data.m_def).lower()
    assert len(archive.data.cycles[0].current) == 446
    assert round(archive.data.properties.limit_potential_1.magnitude, 5) == 0.6
    assert len(archive.data.figures) == 1  # no current density (no sample area)
    assert len(archive.data.cycles[0].figures) == 2  # no current density


def test_chi_bin_ca_acmd_parser():
    file = 'chi_chronoamperometry.bin'
    archive = get_archive(file)
    assert archive.data
    assert 'chronoamperometry' in str(archive.data.m_def).lower()
    assert round(archive.data.datetime.timestamp(), 0) == 1761586027
    assert len(archive.data.current) == 6000
    assert len(archive.data.current) == len(archive.data.time)
    assert round(archive.data.current[0].to('A').magnitude, 8) == -0.00001007
    assert round(archive.data.properties.step_1_potential.magnitude, 3) == 0.001
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 1


def test_chi_bin_cp_acmd_parser():
    file = 'chi_chronopotentiometry.bin'
    archive = get_archive(file)
    assert archive.data
    assert 'chronopotentiometry' in str(archive.data.m_def).lower()
    assert archive.data.properties.lower_limit_potential.magnitude == -1
    assert len(archive.data.voltage) == 900
    assert len(archive.data.voltage) == len(archive.data.time)
    assert round(archive.data.voltage[0].magnitude, 4) == 0.3532
    assert round(archive.data.properties.step_2_current.magnitude, 4) == 0.0007
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 1


def test_chi_bin_cv_acmd_parser():
    file = 'chi_cyclic_voltammetry.bin'
    archive = get_archive(file)
    assert archive.data
    assert 'cyclicvolt' in str(archive.data.m_def).lower()
    assert len(archive.data.cycles[0].current) == 2100
    assert round(archive.data.properties.limit_potential_1.magnitude, 5) == 0.65
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 1  # no area from chi file
    assert len(archive.data.cycles[0].figures) == 0  # no time from chi file


def test_chi_bin_eis_acmd_parser():
    file = 'chi_impedance.bin'
    archive = get_archive(file)
    assert archive.data
    assert 'peis' in str(archive.data.m_def).lower()
    assert len(archive.data.measurements[0].data.frequency) == 61
    assert round(archive.data.measurements[0].data.z_real[0].magnitude, 4) == 1.5701
    assert round(archive.data.measurements[0].ac_voltage.magnitude, 1) == 5.0
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 2
    assert len(archive.data.measurements[0].data.figures) == 0  # no time from chi file


def test_chi_bin_lsv_acmd_parser():
    file = 'chi_linear_sweep_voltammetry.bin'
    archive = get_archive(file)
    assert archive.data
    assert 'linear' in str(archive.data.m_def).lower()
    assert round(archive.data.datetime.timestamp(), 0) == 1756232620
    assert len(archive.data.current) == 300
    assert round(archive.data.voltage[0].magnitude, 5) == 0.4
    assert round(archive.data.properties.scan_rate.to('V/s').magnitude, 3) == 0.001
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 1  # no time from chi file


def test_chi_txt_ca_acmd_parser():
    file = 'chi_chronoamperometry.txt'
    archive = get_archive(file)
    assert archive.data
    assert 'chronoamperometry' in str(archive.data.m_def).lower()
    assert round(archive.data.datetime.timestamp(), 0) == 1761586027
    assert len(archive.data.current) == 6000
    assert len(archive.data.current) == len(archive.data.time)
    assert round(archive.data.current[0].to('A').magnitude, 8) == -0.00001007
    assert round(archive.data.properties.step_1_potential.magnitude, 3) == 0.001
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 1


def test_chi_txt_cp_acmd_parser():
    file = 'chi_chronopotentiometry.txt'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.properties.lower_limit_potential.magnitude == -1
    assert 'chronopotentiometry' in str(archive.data.m_def).lower()
    assert round(archive.data.voltage[0].magnitude, 4) == 0.3532
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 1


def test_chi_txt_lsv_acmd_parser():
    file = 'LSV.txt'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.properties.scan_rate.magnitude == 5
    assert 'linear' in str(archive.data.m_def).lower()
    assert round(archive.data.voltage[0].magnitude, 5) == -0.2
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 1  # no time from chi file


def test_chi_txt_eis_acmd_parser():
    file = 'EIS -0,48 V.txt'
    archive = get_archive(file)
    assert archive.data
    assert 'peis' in str(archive.data.m_def).lower()
    assert len(archive.data.measurements[0].data.frequency) == 73
    assert round(archive.data.measurements[0].ac_voltage.magnitude, 1) == 5.0
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 2
    assert len(archive.data.measurements[0].data.figures) == 0  # no time from chi file


def test_chi_txt_cv_acmd_parser():
    file = 'CV-1T.txt'
    archive = get_archive(file)
    assert archive.data
    assert 'cyclicvolt' in str(archive.data.m_def).lower()
    assert len(archive.data.cycles[0].current) == 1400
    assert round(archive.data.properties.limit_potential_1.magnitude, 5) == 0.2
    assert archive.data.station == 'CHI760E'
    assert len(archive.data.figures) == 1  # no area from chi file
    assert len(archive.data.cycles[0].figures) == 0  # no time from chi file


def test_palmense_lsv_acmd_parser():
    file = '05_N2_LSV_10mV_1600rpm.pssession'
    archive = get_archive(file)
    assert archive.data
    assert 'linear' in str(archive.data.m_def).lower()
    assert round(archive.data.datetime.timestamp(), 0) == 1752740575
    assert len(archive.data.current) == 121
    assert round(archive.data.voltage[0].magnitude, 5) == -0.09996
    assert len(archive.data.figures) == 4  # no charge density (area missing)


def test_palmense_ocp_acmd_parser():
    file = '01_N2_OCP.pssession'
    archive = get_archive(file)
    assert archive.data
    assert 'open' in str(archive.data.m_def).lower()
    assert round(archive.data.datetime.timestamp(), 0) == 1752739293
    assert len(archive.data.voltage) == 61
    assert round(archive.data.voltage[0].magnitude, 5) == 0.96293
    assert len(archive.data.figures) == 2


def test_palmense_cv_acmd_parser():
    file = '04_N2_CV_50mV.pssession'
    archive = get_archive(file)
    assert archive.data
    assert 'cyclic' in str(archive.data.m_def).lower()
    assert round(archive.data.datetime.timestamp(), 0) == 1752739815
    assert len(archive.data.cycles) == 3
    assert round(archive.data.cycles[0].voltage[0].magnitude, 5) == 0.02496
    assert len(archive.data.figures) == 1
    assert len(archive.data.cycles[0].figures) == 3


def test_palmense_peis_acmd_parser():
    file = '11_PEIS_700mV.pssession'
    archive = get_archive(file)
    assert archive.data
    assert 'peis' in str(archive.data.m_def).lower()
    assert round(archive.data.datetime.timestamp(), 0) == 1752741445
    assert len(archive.data.measurements[0].data.frequency) == 64
    assert round(archive.data.measurements[0].data.frequency[0].magnitude, 5) == 200000
    assert len(archive.data.figures) == 2
    assert (
        len(archive.data.measurements[0].data.figures) == 0
    )  # no time from pssession file


def test_palmense_cp_acmd_parser():
    file = '05_N2_CP_10mAcm2_24h.pssession'
    archive = get_archive(file)
    assert archive.data
    assert 'chronopotentiometry' in str(archive.data.m_def).lower()
    assert round(archive.data.datetime.timestamp(), 0) == 1752495542
    assert len(archive.data.voltage) == 1441
    assert round(archive.data.voltage[0].magnitude, 5) == 0.65457
    assert len(archive.data.figures) == 3


def test_palmense_ca_acmd_parser():
    file = 'palmsens_ca.pssession'
    archive = get_archive(file)
    assert archive.data
    assert 'chronoamperometry' in str(archive.data.m_def).lower()
    assert round(archive.data.datetime.timestamp(), 0) == 1738771707
    assert len(archive.data.voltage) == 101
    assert round(archive.data.current[0].magnitude, 5) == 0.00179
    assert len(archive.data.figures) == 3


def test_tfc_sputtering_parser():
    file = 'tfc_sputtering.xlsx'
    archive = get_archive(file)
    assert archive.data
    assert archive.data.targets
    assert archive.data.process_properties
    assert archive.data.observables
    assert archive.data.holder == '6" Wafer'
    assert archive.data.process_properties[0].sputter_pressure.magnitude == 0.0167
    assert archive.data.targets[0].name == '1) Al'
    assert archive.data.observables[0].temperature.magnitude == 25
    assert len(archive.data.figures) == 1


def test_necc_ecgc_excel():
    file = '20260227_necc_ec_gc_template.xlsx'
    archive = get_archive(file)
    normalize_all(archive)
    assert archive.data
    assert archive.data.properties
    assert archive.data.properties.chronoanalysis_method == 'CP'
    assert archive.data.properties.bleedline_flow_rate.magnitude == 10
    assert archive.data.properties.feed_gases[0].name == 'CO'
    assert len(archive.data.gaschromatographies) == 6
    h2 = archive.data.gaschromatographies[4]
    assert h2.gas_type == 'H2'
    assert round(h2.ppm[2].magnitude, 3) == 37833.812
    assert archive.data.potentiometry
    assert len(archive.data.potentiometry.current) == 21601
    assert archive.data.potentiometry.maximum_current.magnitude == 800.538
    assert archive.data.potentiometry.datetime[0] == pd.Timestamp(
        '2026-01-19 10:53:39.854000+0000', tz='UTC'
    )
    assert archive.data.fe_results
    assert archive.data.fe_results
    assert archive.data.ph
    assert archive.data.ph.datetime[0] == pd.Timestamp(
        '2026-01-19 10:43:33+0000', tz='UTC'
    )
    assert archive.data.ph.ph_value[0] == 12.273


def test_girlsday_emar_showcase_parser():
    file = 'girlsday_emarshowcase_20Deg.txt'
    archive = get_archive(file)
    normalize_all(archive)
    assert archive.data
    assert archive.data.data_file
    assert archive.data.temperature.magnitude == 20
    assert round(archive.data.datetime.timestamp(), 0) == 1769703555
    assert archive.data.emar_showcase
    assert archive.data.emar_showcase.pH[0] == 7.785
    assert archive.data.emar_showcase.timestamp[-1].magnitude == 1160
