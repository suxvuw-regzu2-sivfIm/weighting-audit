"""Synthetic invariants + frozen, independent real-data regression tests."""
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
from weighting_audit import audit

EXAMPLES=Path(__file__).resolve().parents[1]/'examples'
class TestEvaluationAudit(unittest.TestCase):
    def test_synthetic_true_reversal_and_covariance_identity(self):
        f=pd.DataFrame({'cell':['A']+['B']*9,'record_key':list(range(10)),
                        'q_Ah':[0.010]*10,'baseline_Ah':[0.010]+[0.012]*9,
                        'history_Ah':[0.020]+[0.010]*9})
        r=audit(f)
        self.assertTrue(r.summary['sign_reversal'])
        self.assertAlmostEqual(r.summary['record_delta_mAh'],-0.8,places=9)
        self.assertAlmostEqual(r.summary['cell_delta_mAh'],4.0,places=9)
        self.assertAlmostEqual(r.summary['weighting_identity_gap_mAh'],r.summary['weighting_identity_covariance_over_mean_n_mAh'],places=9)
    def test_equal_counts_cannot_reverse(self):
        f=pd.DataFrame({'cell':['A','A','B','B'],'record_key':[1,2,3,4],
                        'q_Ah':[1,1,1,1],'baseline_Ah':[1,1,1,1],
                        'history_Ah':[1,1,1.01,1.01]})
        r=audit(f);self.assertFalse(r.summary['sign_reversal'])
        self.assertAlmostEqual(r.summary['cell_delta_mAh'],r.summary['record_delta_mAh'])
    def test_mixed_explicit_unit_conversion(self):
        f=pd.DataFrame({'cell':['A'],'record_key':['1'],'q_Ah':[2.0],
                        'baseline_Ah':[2100], 'history_Ah':[2000000]})
        r=audit(f,baseline_unit='mAh',history_unit='uAh')
        self.assertAlmostEqual(r.summary['record_MAE_baseline_mAh'],100)
        self.assertAlmostEqual(r.summary['record_MAE_history_mAh'],0)
    def test_non_numeric_nonfinite_rejected(self):
        f=pd.DataFrame({'cell':['A'],'record_key':['1'],'q_Ah':[np.inf],
                        'baseline_Ah':[2], 'history_Ah':[2]})
        with self.assertRaises(ValueError):audit(f)
        f['q_Ah']='invalid'
        with self.assertRaises(ValueError):audit(f)
        with self.assertRaises(ValueError):audit(f,baseline_unit='Wh')
    def test_paired_dropping_and_no_population_change(self):
        f=pd.DataFrame({'cell':['A','A','B'],'record_key':[1,2,3],
                        'q_Ah':[1,1,None],'baseline_Ah':[1.1,1.1,1.2],
                        'history_Ah':[1,1,1]})
        with self.assertRaises(ValueError):audit(f)
        r=audit(f,missing='drop')
        self.assertEqual((r.summary['n_records'],r.dropped_records),(2,1))
    def test_duplicate_record_fails_even_with_different_cells(self):
        f=pd.DataFrame({'cell':['A','B'],'record_key':['X','X'],
                        'q_Ah':[1,1],'baseline_Ah':[1,1], 'history_Ah':[1,1]})
        with self.assertRaisesRegex(ValueError,'Duplicate'):audit(f)
    def test_empty_and_negative(self):
        with self.assertRaises(ValueError):audit(pd.DataFrame(columns=['cell','record_key','q_Ah','baseline_Ah','history_Ah']))
        f=pd.DataFrame({'cell':['A'],'record_key':['1'],'q_Ah':[-1], 'baseline_Ah':[-1],'history_Ah':[-1]})
        with self.assertRaises(ValueError):audit(f)
    def test_frozen_kit_rf_reference(self):
        r=audit(pd.read_csv(EXAMPLES/'kit_rf_original_3744.csv'))
        self.assertTrue(r.summary['sign_reversal'])
        for k,v in [('record_MAE_baseline_mAh',62.474558),('record_MAE_history_mAh',46.686797),('cell_MAE_baseline_mAh',69.942782),('cell_MAE_history_mAh',92.778524)]:
            self.assertAlmostEqual(r.summary[k],v,places=4)
        self.assertEqual((r.summary['n_records'],r.summary['n_cells']),(3744,228))
    def test_frozen_kit_ridge_counterexample(self):
        r=audit(pd.read_csv(EXAMPLES/'kit_ridge_original_3744.csv'))
        self.assertFalse(r.summary['sign_reversal'])
        self.assertLess(r.summary['record_delta_mAh'],0)
        self.assertLess(r.summary['cell_delta_mAh'],0)
    def test_omission_primary_case(self):
        r=audit(pd.read_csv(EXAMPLES/'kit_rf_omit_mode_3744.csv'))
        self.assertTrue(r.summary['sign_reversal'])
        self.assertAlmostEqual(r.summary['record_MAE_baseline_mAh'],59.786847,places=4)
        self.assertAlmostEqual(r.summary['record_MAE_history_mAh'],45.549615,places=4)
        self.assertAlmostEqual(r.summary['cell_MAE_baseline_mAh'],58.635043,places=4)
        self.assertAlmostEqual(r.summary['cell_MAE_history_mAh'],87.681810,places=4)

if __name__=='__main__': unittest.main()

class TestFreshRefitRegression(unittest.TestCase):
    def test_new_omission_rf_and_ridge_locked_outputs(self):
        for model, vals in [('rf',(59.971360,45.338755,58.749949,87.289536)),
                            ('ridge',(130.642198,53.458741,132.646017,93.741246))]:
            r=audit(pd.read_csv(EXAMPLES.parent/'output'/f'{model}_omit_mode_current_3744.csv'))
            for k,v in zip(('record_MAE_baseline_mAh','record_MAE_history_mAh','cell_MAE_baseline_mAh','cell_MAE_history_mAh'),vals):
                self.assertAlmostEqual(r.summary[k],v,places=4)

class TestPaperMainOutput(unittest.TestCase):
    def test_paper_primary_uses_new_refit_not_archived(self):
        r=audit(pd.read_csv(EXAMPLES/'kit_rf_primary_3744.csv'))
        self.assertAlmostEqual(r.summary['record_MAE_baseline_mAh'],59.971360,places=4)
        self.assertAlmostEqual(r.summary['record_MAE_history_mAh'],45.338755,places=4)
        self.assertAlmostEqual(r.summary['cell_MAE_baseline_mAh'],58.749949,places=4)
        self.assertAlmostEqual(r.summary['cell_MAE_history_mAh'],87.289536,places=4)

class TestInputEdgeCases(unittest.TestCase):
    def test_conversion_overflow_is_rejected(self):
        f=pd.DataFrame({'cell':['A'],'record_key':['large'],'q_Ah':[1e308],
                       'baseline_Ah':[1e308], 'history_Ah':[1e308]})
        with self.assertRaisesRegex(ValueError,'overflowed'):
            audit(f)

    def test_all_missing_values_cannot_create_empty_population(self):
        f=pd.DataFrame({'cell':['A'],'record_key':['r1'],'q_Ah':[float('nan')],
                        'baseline_Ah':[1.0],'history_Ah':[1.0]})
        with self.assertRaisesRegex(ValueError,'No complete paired records'):
            audit(f,missing='drop')

    def test_near_zero_increment_not_falsely_flagged(self):
        f=pd.DataFrame({'cell':['A','B'], 'record_key':['a','b'], 'q_Ah':[1.,1.],
                        'baseline_Ah':[1.,1.], 'history_Ah':[1.,1.]})
        r=audit(f)
        self.assertFalse(r.summary['sign_reversal'])
        self.assertEqual(r.summary['record_increment_sign'],0)

    def test_conflicting_role_column_names_are_rejected(self):
        f=pd.DataFrame({'cell':['A'],'record_key':['1'],'q_Ah':[1.],
                        'baseline_Ah':[1.], 'history_Ah':[1.]})
        with self.assertRaisesRegex(ValueError,'must be distinct'):
            audit(f, baseline_col='q_Ah')
