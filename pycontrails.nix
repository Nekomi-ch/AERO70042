{
	lib,
	buildPythonPackage,
	fetchPypi,
  	setuptools,
	wheel,
}:

buildPythonPackage rec {
	pname = "pycontrails";
	version = "0.64.0";

	src = fetchPypi {
    	inherit pname version;
    	hash = "";
  	};

	build-system = [
		setuptools
		wheel
	];

	doCheck = false;
	

}
