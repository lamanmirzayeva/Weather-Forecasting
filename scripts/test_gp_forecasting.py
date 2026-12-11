"""Check exact GP predictions, noise variance, chronology, and missing calendars."""
import unittest
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from gp_forecasting import (fit_gp, make_kernel, predict_at_origin, rolling_gp,
                            elapsed_days)


class GaussianProcessProtocolTests(unittest.TestCase):
    def setUp(self):
        dates = pd.date_range('2020-02-01', periods=65)
        self.y = pd.Series(8+np.sin(np.arange(65)/5), index=dates)
        self.y.iloc[10] = np.nan
        self.kernel = make_kernel('composite')
        model, self.mean, self.scale = fit_gp(self.y.iloc[:45], self.kernel, None)
        self.kernel = model.kernel_

    def test_matches_independent_sklearn_conditioning_at_multiple_origins(self):
        frame = rolling_gp(self.y, self.kernel, self.mean, self.scale, self.y.index[45])
        for origin in self.y.index[[44, 48, 53]]:
            expected = predict_at_origin(self.y, self.kernel, self.mean, self.scale, origin)
            actual = frame[frame.origin.eq(origin)]
            np.testing.assert_allclose(actual.prediction, expected.prediction, atol=1e-9)
            np.testing.assert_allclose(actual['std'], expected['std'], atol=1e-9)
        self.assertEqual(frame.groupby('horizon').size().to_dict(), {1: 20, 7: 14})
        self.assertTrue(((frame.target-frame.origin).dt.days == frame.horizon).all())

    def test_future_perturbation_cannot_change_previously_issued_forecasts(self):
        original = rolling_gp(self.y, self.kernel, self.mean, self.scale, self.y.index[45])
        altered = self.y.copy()
        altered.iloc[50:] += 1000
        rerun = rolling_gp(altered, self.kernel, self.mean, self.scale, self.y.index[45])
        early = original.origin < self.y.index[50]
        np.testing.assert_allclose(original.loc[early, 'prediction'], rerun.loc[early, 'prediction'])
        np.testing.assert_allclose(original['std'], rerun['std'])

    def test_missing_evaluation_day_does_not_shift_dates(self):
        y = self.y.copy()
        y.iloc[48] = np.nan
        frame = rolling_gp(y, self.kernel, self.mean, self.scale, y.index[45])
        self.assertFalse(frame.target.eq(y.index[48]).any())
        self.assertTrue(((frame.target-frame.origin).dt.days == frame.horizon).all())
        self.assertEqual(float(elapsed_days(y.index[[0, 29]])[1, 0]
                               -elapsed_days(y.index[[0, 29]])[0, 0]), 29.)


if __name__ == '__main__':
    with threadpool_limits(limits=2):
        unittest.main()
