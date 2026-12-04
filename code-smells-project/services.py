from database import hash_password, verify_password
from repositories import ProdutoRepository, UsuarioRepository, PedidoRepository


CATEGORIAS_VALIDAS = {"informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"}
STATUS_VALIDOS = {"pendente", "aprovado", "enviado", "entregue", "cancelado"}


class ValidationError(Exception):
    pass


class NotFoundError(Exception):
    pass


class ProdutoService:
    def __init__(self, db_path):
        self.repository = ProdutoRepository(db_path)

    def validar_produto(self, dados):
        if not dados:
            raise ValidationError("Dados inválidos")
        for campo in ("nome", "preco", "estoque"):
            if campo not in dados:
                raise ValidationError("{} é obrigatório".format(campo.capitalize()))
        nome = dados["nome"]
        preco = dados["preco"]
        estoque = dados["estoque"]
        categoria = dados.get("categoria", "geral")
        if preco < 0:
            raise ValidationError("Preço não pode ser negativo")
        if estoque < 0:
            raise ValidationError("Estoque não pode ser negativo")
        if len(nome) < 2:
            raise ValidationError("Nome muito curto")
        if len(nome) > 200:
            raise ValidationError("Nome muito longo")
        if categoria not in CATEGORIAS_VALIDAS:
            raise ValidationError("Categoria inválida")
        return nome, dados.get("descricao", ""), preco, estoque, categoria

    def listar(self):
        return self.repository.listar()

    def buscar(self, produto_id):
        produto = self.repository.buscar_por_id(produto_id)
        if not produto:
            raise NotFoundError("Produto não encontrado")
        return produto

    def criar(self, dados):
        nome, descricao, preco, estoque, categoria = self.validar_produto(dados)
        return self.repository.criar(nome, descricao, preco, estoque, categoria)

    def atualizar(self, produto_id, dados):
        self.buscar(produto_id)
        nome, descricao, preco, estoque, categoria = self.validar_produto(dados)
        self.repository.atualizar(produto_id, nome, descricao, preco, estoque, categoria)

    def deletar(self, produto_id):
        self.buscar(produto_id)
        self.repository.deletar(produto_id)

    def pesquisar(self, termo, categoria, preco_min, preco_max):
        if preco_min is not None:
            try:
                preco_min = float(preco_min)
            except (TypeError, ValueError):
                raise ValidationError("preco_min inválido")
        if preco_max is not None:
            try:
                preco_max = float(preco_max)
            except (TypeError, ValueError):
                raise ValidationError("preco_max inválido")
        return self.repository.buscar(termo, categoria, preco_min, preco_max)


class UsuarioService:
    def __init__(self, db_path):
        self.repository = UsuarioRepository(db_path)

    def listar(self):
        return self.repository.listar()

    def buscar(self, usuario_id):
        usuario = self.repository.buscar_por_id(usuario_id)
        if not usuario:
            raise NotFoundError("Usuário não encontrado")
        return usuario

    def criar(self, dados):
        if not dados:
            raise ValidationError("Dados inválidos")
        nome = dados.get("nome", "")
        email = dados.get("email", "")
        senha = dados.get("senha", "")
        if not nome or not email or not senha:
            raise ValidationError("Nome, email e senha são obrigatórios")
        return self.repository.criar(nome, email, hash_password(senha))

    def login(self, dados):
        if not dados:
            raise ValidationError("Dados inválidos")
        email = dados.get("email", "")
        senha = dados.get("senha", "")
        if not email or not senha:
            raise ValidationError("Email e senha são obrigatórios")
        usuario = self.repository.buscar_credenciais(email)
        if not usuario or not verify_password(senha, usuario["senha"]):
            return None
        return {
            "id": usuario["id"],
            "nome": usuario["nome"],
            "email": usuario["email"],
            "tipo": usuario["tipo"],
        }


class PedidoService:
    def __init__(self, db_path):
        self.repository = PedidoRepository(db_path)

    def criar(self, dados):
        if not dados:
            raise ValidationError("Dados inválidos")
        usuario_id = dados.get("usuario_id")
        itens = dados.get("itens", [])
        if not usuario_id:
            raise ValidationError("Usuario ID é obrigatório")
        if not itens:
            raise ValidationError("Pedido deve ter pelo menos 1 item")
        for item in itens:
            if "produto_id" not in item or "quantidade" not in item:
                raise ValidationError("Item inválido")
        return self.repository.criar(usuario_id, itens)

    def listar_usuario(self, usuario_id):
        return self.repository.listar_usuario(usuario_id)

    def listar_todos(self):
        return self.repository.listar_todos()

    def atualizar_status(self, pedido_id, dados):
        if not dados:
            raise ValidationError("Dados inválidos")
        novo_status = dados.get("status", "")
        if novo_status not in STATUS_VALIDOS:
            raise ValidationError("Status inválido")
        self.repository.atualizar_status(pedido_id, novo_status)
        return novo_status

    def relatorio(self):
        return self.repository.relatorio_vendas()
