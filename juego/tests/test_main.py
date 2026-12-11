"""Pruebas del punto de entrada de Ampay TV."""
from contextlib import redirect_stdout
from io import StringIO
import sys
import unittest
from unittest.mock import patch

from main import main


class TestMain(unittest.TestCase):
    def test_ayuda_de_la_linea_de_comandos(self):
        salida = StringIO()
        with patch.object(sys, "argv", ["main.py", "--help"]), redirect_stdout(salida):
            with self.assertRaises(SystemExit) as resultado:
                main()
        self.assertEqual(resultado.exception.code, 0)
        self.assertIn("--mudo", salida.getvalue())
