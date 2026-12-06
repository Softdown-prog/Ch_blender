"""Arquivos de autoria de uma montaria: lista explícita, sem caminhos externos."""
import re

MOUNT_IDS=('warhorse','mountain-goat','imperial-elk','fire-lion','sand-basilisk',
           'cavern-bear','silver-unicorn','dark-griffin','cargo-beetle','tidal-hippocampus')


def model_files(recipe):
    if recipe.get('assetId') not in MOUNT_IDS:raise ValueError('Montaria fora do catálogo')
    model=recipe['model'];files=model.get('files',[model['script']])
    if not isinstance(files,list) or not files or not all(isinstance(name,str) and re.fullmatch(r'[a-z][a-z0-9_]*\.py',name) for name in files):
        raise ValueError('Modelo exige nomes Python locais explícitos')
    if model['script'] not in files or len(set(files))!=len(files):
        raise ValueError('Entrada ausente ou arquivo duplicado')
    return tuple(files)
