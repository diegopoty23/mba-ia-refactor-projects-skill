from database import get_db


class ProdutoRepository:
    def __init__(self, db_path):
        self.db_path = db_path

    def db(self):
        return get_db(self.db_path)

    def listar(self):
        return [dict(row) for row in self.db().execute("SELECT * FROM produtos").fetchall()]

    def buscar_por_id(self, produto_id):
        row = self.db().execute(
            "SELECT * FROM produtos WHERE id = ?", (produto_id,)
        ).fetchone()
        return dict(row) if row else None

    def criar(self, nome, descricao, preco, estoque, categoria):
        cursor = self.db().execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            (nome, descricao, preco, estoque, categoria),
        )
        self.db().commit()
        return cursor.lastrowid

    def atualizar(self, produto_id, nome, descricao, preco, estoque, categoria):
        self.db().execute(
            "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        )
        self.db().commit()

    def deletar(self, produto_id):
        self.db().execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
        self.db().commit()

    def buscar(self, termo, categoria, preco_min, preco_max):
        clauses = ["1 = 1"]
        params = []
        if termo:
            clauses.append("(nome LIKE ? OR descricao LIKE ?)")
            busca = "%{}%".format(termo)
            params.extend([busca, busca])
        if categoria:
            clauses.append("categoria = ?")
            params.append(categoria)
        if preco_min is not None:
            clauses.append("preco >= ?")
            params.append(preco_min)
        if preco_max is not None:
            clauses.append("preco <= ?")
            params.append(preco_max)
        query = "SELECT * FROM produtos WHERE " + " AND ".join(clauses)
        return [dict(row) for row in self.db().execute(query, tuple(params)).fetchall()]


class UsuarioRepository:
    def __init__(self, db_path):
        self.db_path = db_path

    def db(self):
        return get_db(self.db_path)

    def listar(self):
        return [dict(row) for row in self.db().execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios"
        ).fetchall()]

    def buscar_por_id(self, usuario_id):
        row = self.db().execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()
        return dict(row) if row else None

    def buscar_credenciais(self, email):
        row = self.db().execute(
            "SELECT id, nome, email, senha, tipo, criado_em FROM usuarios WHERE email = ?",
            (email,),
        ).fetchone()
        return dict(row) if row else None

    def criar(self, nome, email, senha_hash, tipo="cliente"):
        cursor = self.db().execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, tipo),
        )
        self.db().commit()
        return cursor.lastrowid


class PedidoRepository:
    def __init__(self, db_path):
        self.db_path = db_path

    def db(self):
        return get_db(self.db_path)

    def criar(self, usuario_id, itens):
        db = self.db()
        with db:
            usuario = db.execute(
                "SELECT id FROM usuarios WHERE id = ?", (usuario_id,)
            ).fetchone()
            if usuario is None:
                return {"erro": "Usuário não encontrado"}

            total = 0
            produtos = []
            quantidades_por_produto = {}
            for item in itens:
                produto_id = item["produto_id"]
                quantidade = item["quantidade"]
                if not isinstance(quantidade, int) or quantidade <= 0:
                    return {"erro": "Quantidade inválida"}
                produto = db.execute(
                    "SELECT id, nome, preco, estoque FROM produtos WHERE id = ?",
                    (produto_id,),
                ).fetchone()
                if produto is None:
                    return {"erro": "Produto {} não encontrado".format(produto_id)}
                quantidade_total = quantidades_por_produto.get(produto_id, 0) + quantidade
                if produto["estoque"] < quantidade_total:
                    return {"erro": "Estoque insuficiente para " + produto["nome"]}
                total += produto["preco"] * quantidade
                produtos.append((produto, quantidade))
                quantidades_por_produto[produto_id] = quantidade_total

            cursor = db.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
                (usuario_id, total),
            )
            pedido_id = cursor.lastrowid
            for produto, quantidade in produtos:
                db.execute(
                    "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                    (pedido_id, produto["id"], quantidade, produto["preco"]),
                )
                db.execute(
                    "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                    (quantidade, produto["id"]),
                )
        return {"pedido_id": pedido_id, "total": total}

    def _montar_pedidos(self, rows):
        pedido_ids = [row["id"] for row in rows]
        pedidos = []
        if not pedido_ids:
            return pedidos
        placeholders = ",".join("?" for _ in pedido_ids)
        itens = self.db().execute(
            "SELECT ip.pedido_id, ip.produto_id, p.nome AS produto_nome, "
            "ip.quantidade, ip.preco_unitario "
            "FROM itens_pedido ip LEFT JOIN produtos p ON p.id = ip.produto_id "
            "WHERE ip.pedido_id IN ({})".format(placeholders),
            tuple(pedido_ids),
        ).fetchall()
        itens_por_pedido = {pedido_id: [] for pedido_id in pedido_ids}
        for item in itens:
            itens_por_pedido[item["pedido_id"]].append({
                "produto_id": item["produto_id"],
                "produto_nome": item["produto_nome"] if item["produto_nome"] else "Desconhecido",
                "quantidade": item["quantidade"],
                "preco_unitario": item["preco_unitario"],
            })
        for row in rows:
            pedidos.append({
                "id": row["id"],
                "usuario_id": row["usuario_id"],
                "status": row["status"],
                "total": row["total"],
                "criado_em": row["criado_em"],
                "itens": itens_por_pedido[row["id"]],
            })
        return pedidos

    def listar_usuario(self, usuario_id):
        rows = self.db().execute(
            "SELECT * FROM pedidos WHERE usuario_id = ?", (usuario_id,)
        ).fetchall()
        return self._montar_pedidos(rows)

    def listar_todos(self):
        rows = self.db().execute("SELECT * FROM pedidos").fetchall()
        return self._montar_pedidos(rows)

    def atualizar_status(self, pedido_id, novo_status):
        self.db().execute(
            "UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id)
        )
        self.db().commit()

    def relatorio_vendas(self):
        db = self.db()
        total = db.execute("SELECT COUNT(*) AS total FROM pedidos").fetchone()["total"]
        faturamento_row = db.execute("SELECT SUM(total) AS total FROM pedidos").fetchone()
        faturamento = faturamento_row["total"] or 0
        status = {}
        for row in db.execute(
            "SELECT status, COUNT(*) AS total FROM pedidos GROUP BY status"
        ).fetchall():
            status[row["status"]] = row["total"]
        desconto = 0
        if faturamento > 10000:
            desconto = faturamento * 0.1
        elif faturamento > 5000:
            desconto = faturamento * 0.05
        elif faturamento > 1000:
            desconto = faturamento * 0.02
        return {
            "total_pedidos": total,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": status.get("pendente", 0),
            "pedidos_aprovados": status.get("aprovado", 0),
            "pedidos_cancelados": status.get("cancelado", 0),
            "ticket_medio": round(faturamento / total, 2) if total > 0 else 0,
        }
