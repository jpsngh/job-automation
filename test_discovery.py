"""Offline checks for the discovery queue. No user profile or network required."""
import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import discover_jobs as d


def posting(number, title='IT Support Specialist'):
    return dict(id=str(number), text=title, categories=dict(
        location='Toronto, ON', commitment='Full-time'),
        hostedUrl='https://jobs.example.org/' + str(number))


class QueueTests(unittest.TestCase):
    def test_run(self):
        with tempfile.TemporaryDirectory() as path, patch.multiple(
            d, store=Path(path), boards={'lever':['example']}
        ), patch.object(d, 'history') as tracker, patch.object(
            d, 'fetch'
        ) as fetch, contextlib.redirect_stdout(io.StringIO()):
            def rows(name):
                with (Path(path)/(name+'.csv')).open(encoding='utf-8-sig') as f:
                    return list(csv.DictReader(f))
            tracker.return_value=[]
            fetch.return_value=[posting(1), posting(1), posting(2, 'Bilingual IT Support')]
            d.main()
            self.assertEqual([x['ID'] for x in rows('priority')], ['1'])
            d.park('example','1')
            d.main()
            self.assertFalse(rows('delta'))
            self.assertFalse(rows('priority'))
            fetch.return_value=[posting(1,'Network Administrator')]
            d.main()
            self.assertEqual(len(rows('priority')),1)
            fetch.side_effect=TimeoutError('unreachable')
            d.main()
            self.assertEqual(rows('queue')[0]['Lane'],'Offline')
            self.assertFalse(rows('priority'))
            fetch.side_effect=None
            tracker.return_value=[dict(Employer='Example', ID='1', URL='',Status='Pending')]
            d.main()
            self.assertFalse(rows('queue'))

    def test_formats(self):
        sample=dict(name='IT Support', location=dict(city='Toronto',country='ca'),
                    company=dict(identifier='example'), id='100',
                    releasedDate='2026-12-01T10:00:00Z')
        self.assertEqual(d.unpack('smart',sample)[2],
                         'https://jobs.smartrecruiters.com/example/100')
        self.assertEqual(d.safe('=1+2'),"'=1+2")


if __name__=='__main__':
    unittest.main()

