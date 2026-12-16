from datetime import date, timedelta

import pytest

from comun import copias


def preparar(raiz):
    raiz.mkdir()
    (raiz / 'Leads Google Maps.csv').write_text('Nombre del negocio\nTaller\n', encoding='utf-8')
    (raiz / 'bajas.txt').write_text('612345678\n', encoding='utf-8')
    (raiz / '.env').write_text('CLAVE=secreta\n', encoding='utf-8')


def test_copia_y_restaura_los_datos_sin_las_claves(tmp_path):
    preparar(tmp_path / 'p')
    archivo = copias.crear(tmp_path / 'p', tmp_path / 'c')
    nombres = copias.restaurar(archivo, tmp_path / 'r')

    assert sorted(nombres) == ['Leads Google Maps.csv', 'bajas.txt']
    assert (tmp_path / 'r' / 'bajas.txt').read_text() == '612345678\n'
    assert archivo.stat().st_mode & 0o777 == 0o600


def test_conserva_solo_las_ultimas_y_una_por_dia(tmp_path):
    preparar(tmp_path / 'p')
    for i in range(5):
        for _ in range(2):
            copias.crear(tmp_path / 'p', tmp_path / 'c', hoy=date(2026, 1, 1) + timedelta(i), conservar=3)

    assert [c.name for c in copias.listar(tmp_path / 'c')] == [f'leads-2026-01-0{d}.tar.gz' for d in (3, 4, 5)]


def test_sin_datos_no_crea_copia_y_no_restaura_encima(tmp_path):
    assert copias.crear(tmp_path / 'vacio', tmp_path / 'c') is None
    preparar(tmp_path / 'p')
    archivo = copias.crear(tmp_path / 'p', tmp_path / 'c')
    with pytest.raises(FileExistsError):
        copias.restaurar(archivo, tmp_path / 'p')
