import ast
import inspect
import textwrap
import unittest

from app.models import Aluno, Pessoa, Professor, TecnicoAdministrativo


class TestConceitosPOO(unittest.TestCase):
    def setUp(self):
        self.aluno = Aluno("Ana", 16, 1.60, "2026001")
        self.professor = Professor("Bruno", 38, 1.75, "História")
        self.tecnico = TecnicoAdministrativo("Carla", 29, 1.68, "Biblioteca")

    def test_se_apresentar_de_aluno(self):
        self.assertEqual(
            self.aluno.SeApresentar(),
            "Olá, meu nome é Ana. Sou aluno(a), matrícula 2026001.",
        )

    def test_se_apresentar_de_professor(self):
        self.assertEqual(
            self.professor.SeApresentar(),
            "Olá, meu nome é Bruno. Sou professor(a) de História.",
        )

    def test_se_apresentar_de_tecnico_administrativo(self):
        self.assertEqual(
            self.tecnico.SeApresentar(),
            "Olá, meu nome é Carla. Trabalho no setor Biblioteca.",
        )

    def test_polimorfismo_com_uma_lista_de_subclasses(self):
        pessoas = [self.aluno, self.professor, self.tecnico]

        apresentacoes = [pessoa.SeApresentar() for pessoa in pessoas]

        self.assertEqual(
            apresentacoes,
            [
                "Olá, meu nome é Ana. Sou aluno(a), matrícula 2026001.",
                "Olá, meu nome é Bruno. Sou professor(a) de História.",
                "Olá, meu nome é Carla. Trabalho no setor Biblioteca.",
            ],
        )

    def test_atributos_encapsulados_e_acessados_pelos_metodos(self):
        casos = [
            (self.aluno, ("_Pessoa__nome", "_Pessoa__idade", "_Pessoa__altura", "_Aluno__matricula")),
            (self.professor, ("_Pessoa__nome", "_Pessoa__idade", "_Pessoa__altura", "_Professor__disciplina")),
            (self.tecnico, ("_Pessoa__nome", "_Pessoa__idade", "_Pessoa__altura", "_TecnicoAdministrativo__setor")),
        ]

        for pessoa, atributos_privados in casos:
            with self.subTest(tipo=type(pessoa).__name__):
                self.assertEqual(set(vars(pessoa)), set(atributos_privados))
                self.assertFalse(hasattr(pessoa, "nome"))
                self.assertFalse(hasattr(pessoa, "idade"))
                self.assertFalse(hasattr(pessoa, "altura"))

        self.aluno.setNome("Ana Maria")
        self.aluno.setIdade(17)
        self.aluno.setAltura(1.61)
        self.aluno.setMatricula("2026002")
        self.assertEqual(self.aluno.getNome(), "Ana Maria")
        self.assertEqual(self.aluno.getIdade(), 17)
        self.assertEqual(self.aluno.getAltura(), 1.61)
        self.assertEqual(self.aluno.getMatricula(), "2026002")

    def test_subclasses_usam_super_e_herdam_atributos_de_pessoa(self):
        for subclasse in (Aluno, Professor, TecnicoAdministrativo):
            with self.subTest(subclasse=subclasse.__name__):
                arvore = ast.parse(textwrap.dedent(inspect.getsource(subclasse.__init__)))
                chamadas_super_init = [
                    no
                    for no in ast.walk(arvore)
                    if isinstance(no, ast.Call)
                    and isinstance(no.func, ast.Attribute)
                    and no.func.attr == "__init__"
                    and isinstance(no.func.value, ast.Call)
                    and isinstance(no.func.value.func, ast.Name)
                    and no.func.value.func.id == "super"
                ]
                self.assertTrue(chamadas_super_init)

        for pessoa, nome, idade, altura in (
            (self.aluno, "Ana", 16, 1.60),
            (self.professor, "Bruno", 38, 1.75),
            (self.tecnico, "Carla", 29, 1.68),
        ):
            with self.subTest(tipo=type(pessoa).__name__):
                self.assertIsInstance(pessoa, Pessoa)
                self.assertEqual(pessoa.getNome(), nome)
                self.assertEqual(pessoa.getIdade(), idade)
                self.assertEqual(pessoa.getAltura(), altura)


if __name__ == "__main__":
    unittest.main()
