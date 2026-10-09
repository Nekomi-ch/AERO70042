let
	pkgs = import <nixpkgs> {};

	python = pkgs.python3.override {
    	self = python;
    	packageOverrides = pyfinal: pyprev: {
      		pycontrails = pyfinal.callPackage ./pycontrails.nix { };
    	};
  	};

in pkgs.mkShell {
	packages = [
    	(pkgs.python3.withPackages (python-pkgs: with python-pkgs; [
      		numpy
      		scipy
			matplotlib
			#cartopy
			xarray
			netcdf4
			pandas
			#pycontrails
    	]))
	];
}
