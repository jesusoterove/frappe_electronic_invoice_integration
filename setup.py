from setuptools import setup, find_packages

with open("requirements.txt") as f:
	install_requires = f.read().strip().split("\n")

# get version from __version__ variable in electronic_invoice_integration/__init__.py
version = "1.0.0"

setup(
	name="electronic-invoice-integration",
	version=version,
	description="Comprehensive electronic invoice integration for ERPNext with AI-powered matching and processing",
	author="MiniMax Agent",
	author_email="support@minimax.com",
	packages=find_packages(),
	zip_safe=False,
	include_package_data=True,
	install_requires=install_requires,
	license="MIT",
	keywords="frappe erpnext electronic invoice integration automation",
	Project_PyPI_URL="https://github.com/minimax/electronic-invoice-integration",
	Project_REPO_URL="https://github.com/minimax/electronic-invoice-integration",
	Package_URL="https://github.com/minimax/electronic-invoice-integration",
	Project_BUGTRACK_URL="https://github.com/minimax/electronic-invoice-integration/issues",
	Project_FEATURE_REQUEST_URL="https://github.com/minimax/electronic-invoice-integration/issues",
	Classifiers=[
		"Development Status :: 5 - Production/Stable",
		"Intended Audience :: Manufacturing",
		"License :: OSI Approved :: MIT License",
		"Operating System :: OS Independent",
		"Programming Language :: Python",
		"Programming Language :: Python :: 3",
		"Programming Language :: Python :: 3.7",
		"Programming Language :: Python :: 3.8",
		"Programming Language :: Python :: 3.9",
		"Programming Language :: Python :: 3.10",
		"Framework :: Frappe",
		"Topic :: Office/Business :: Financial :: Accounting",
		"Topic :: Office/Business :: Financial :: Invoice Processing",
		"Topic :: Software Development :: Libraries :: Python Modules",
	],
	# python_requires=">=3.7",
	# extras_require={
	#     "dev": ["pytest"],
	# },
)