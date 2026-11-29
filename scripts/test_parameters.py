"""Regression checks for category standards and sourced model overrides."""
import unittest
import build


class ParameterStandards(unittest.TestCase):
    def test_seven_categories_have_five_standards(self):
        self.assertEqual(set(build.CATEGORIES), set(build.MECHANICS_BY_CATEGORY))
        self.assertEqual(len(set(build.MECHANICS_BY_CATEGORY.values())), 5)
        for category, mechanics in build.MECHANICS_BY_CATEGORY.items():
            keys = [key for key, _ in mechanics]
            self.assertEqual(len(keys), len(set(keys)))
            html = build.parameter_groups({}, category)
            self.assertIn(build.UNKNOWN_SPEC, html)
            if category in ('arm', 'bimanual'):
                self.assertIn('重复定位精度', html)
                self.assertNotIn('行走速度', html)
                self.assertNotIn('续航时间', html)
            if category in ('quadruped', 'wheeled'):
                self.assertIn('越障高度', html)
                self.assertNotIn('单臂负载', html)
            if category == 'wheeled':
                self.assertIn('轮径', html)

    def test_every_model_keeps_all_sourced_values(self):
        rows = build.read_catalog()
        profiles = build.read_profiles(rows)
        for row in rows:
            profile = profiles[row['id']]
            for model in profile['variants']:
                fields = profile['common'] | model['fields']
                html = build.parameter_groups(fields, row['category'])
                for fact in fields.values():
                    self.assertIn(build.esc(fact['value']), html)
                    self.assertIn(build.esc(fact['url']), html)

    def test_variant_override_and_optional_extension(self):
        url = 'https://example.com/specs'
        profile = {
            'common': {'arm_payload': {'value': 'common', 'url': url}},
            'variants': [{'id': 'test', 'name': 'Test', 'fields': {
                'arm_payload': {'value': 'model override', 'url': url},
            }}],
        }
        html = build.product_parameters(profile, 'quadruped')
        self.assertIn('扩展配置参数', html)
        self.assertIn('model override', html)
        self.assertNotIn('>common<', html)

    def test_overview_never_uses_one_variant_as_family_value(self):
        profile = {'overview': {}, 'common': {}, 'variants': [
            {'fields': {'reach': {'value': 'variant-only', 'url': 'https://example.com/'}}}
        ]}
        html = build.product_overview(profile, 'arm')
        self.assertIn('工作半径', html)
        self.assertNotIn('variant-only', html)
        self.assertNotIn('整机高度', html)


if __name__ == '__main__':
    unittest.main()
