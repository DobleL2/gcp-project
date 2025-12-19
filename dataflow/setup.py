"""Setup file para Dataflow."""

from setuptools import setup, find_packages

setup(
    name='sentiment-analysis-dataflow',
    version='0.1.0',
    packages=find_packages(),
    install_requires=[
        'apache-beam[gcp]==2.50.0',
        'google-cloud-bigquery==3.11.4',
    ],
)

