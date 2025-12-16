# Spot and Match

This is a simple card game generator.

## Build

To build the Spot and Match application, first create a Conda environment with the
required dependencies:

```bash
conda env create -f spot_and_match/environment.yml
```

Then, activate the environment and build the application:

```bash
conda activate spotandmatch
pyinstaller \
  --distpath=app/dist \
  --workpath=app/build \
  --clean \
  --onedir \
  --specpath=app/ \
  --name=SpotAndMatch \
  --contents-directory=. \
  --optimize=2 \
  --windowed \
  --icon=..//icon//spot_and_match.ico \
  -y \
  spot_and_match//app.py
```

Now, the application is built and can be found in the `app/dist`
directory.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE)
file for details.

## Icon attribution

Icon generated with ChatGPT.
