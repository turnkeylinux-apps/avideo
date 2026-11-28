#!/usr/bin/python3
"""Exercise the setup-managed AVideo Apache redirect."""
import importlib.util
import pathlib
import sys
import unittest

sys.path.insert(0, '/usr/lib/inithooks/bin')
spec = importlib.util.spec_from_file_location('avideo', '/usr/lib/inithooks/bin/avideo.py')
avideo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(avideo)


class RedirectTest(unittest.TestCase):
    def test_firstboot_then_reconfigure(self):
        source = pathlib.Path('/etc/apache2/sites-available/avideo.conf').read_text()
        first = avideo.configure_apache(source, 'www.example.com')
        second = avideo.configure_apache(first, '10.77.20.104')
        self.assertIn(r'RewriteCond %{HTTP_HOST} !^10\.77\.20\.104$ [NC]', second)
        self.assertIn('RewriteRule ^/(.*) https://10.77.20.104/$1 [R,L]', second)
        self.assertEqual(second, avideo.configure_apache(second, '10.77.20.104'))
        third = avideo.configure_apache(second, '[2001:db8::1]')
        self.assertIn('https://[2001:db8::1]/$1', third)
        self.assertIn('UseCanonicalName Off', third)

    def test_modified_rule_fails_visibly(self):
        with self.assertRaises(RuntimeError):
            avideo.configure_apache('custom configuration\n', 'video.example.test')

    def test_normalize_hostname_case(self):
        self.assertEqual(avideo.normalize_domain('Video.Example.Test'), 'video.example.test')
        self.assertEqual(avideo.normalize_domain('2001:DB8::1'), '2001:db8::1')


if __name__ == '__main__':
    unittest.main()
