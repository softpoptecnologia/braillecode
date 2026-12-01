"""Instala dependências no venv do cPanel (contorna o botão Pip Install)."""

import subprocess
import sys


def main():
    packages = ['Django==4.2.20']
    print('Python:', sys.executable)
    print('Instalando:', ', '.join(packages))
    subprocess.check_call(
        [sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'],
    )
    subprocess.check_call(
        [sys.executable, '-m', 'pip', 'install', *packages],
    )
    import django

    print('Django instalado:', django.get_version())
    print('OK')


if __name__ == '__main__':
    main()
