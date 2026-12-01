"""Regression checks for category standards and sourced model overrides."""
import unittest
import build


class ParameterStandards(unittest.TestCase):
    def test_all_categories_have_distinct_applicable_fields(self):
        self.assertEqual(set(build.CATEGORIES), set(build.PARAMETER_STANDARDS))
        self.assertEqual(build.PARAMETER_STANDARDS['compact'], build.PARAMETER_STANDARDS['humanoid'])
        for category, groups in build.PARAMETER_STANDARDS.items():
            keys = [key for _, fields in groups for key, _ in fields]
            self.assertEqual(len(keys), len(set(keys)))
            html = build.parameter_groups({}, category)
            if category in ('arm', 'bimanual'):
                self.assertIn('重复定位精度', html)
                self.assertNotIn('行走速度', html)
            if category in ('quadruped', 'wheeled'):
                self.assertIn('防护等级', html)
                self.assertIn('爬坡角度', html)
                self.assertNotIn('单臂负载', html)
            if category == 'wheeled':
                self.assertIn('轮径', html)

    def test_new_parameters_render_for_all_applicable_models(self):
        rows = build.read_catalog()
        profiles = build.read_profiles(rows)
        for row in rows:
            profile = profiles[row['id']]
            for model in profile['variants']:
                fields = profile['common'] | model['fields']
                html = build.parameter_groups(fields, row['category'])
                for key in ('step_height', 'max_slope', 'protection', 'ground_clearance'):
                    if key in fields:
                        self.assertIn(build.esc(fields[key]['value']), html)
                        self.assertIn(build.esc(fields[key]['url']), html)
                if row['id'] in ('unitree-b2', 'unitree-b2-w'):
                    for key in ('step_height', 'max_slope', 'protection'):
                        self.assertIn(key, fields)

    def test_variant_overrides_common_parameters(self):
        url = 'https://example.com/specs'
        profile = {
            'common': {'protection': {'value': 'COMMON_VALUE', 'url': url}},
            'variants': [{'id': 'test', 'name': 'Test', 'fields': {
                'protection': {'value': 'MODEL_OVERRIDE', 'url': url},
            }}],
        }
        html = build.product_parameters(profile, 'quadruped')
        self.assertIn('MODEL_OVERRIDE', html)
        self.assertNotIn('COMMON_VALUE', html)

    def test_unknown_values_remain_explicit(self):
        html = build.parameter_groups({}, 'wheeled')
        self.assertIn('离地间隙', html)
        self.assertIn(build.UNKNOWN_SPEC, html)
        self.assertNotIn('IP67', html)
        self.assertNotIn('href=', html)


if __name__ == '__main__':
    unittest.main()
