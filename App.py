from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# 🔗 Configuração do banco de dados
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:@localhost/academia'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# 🏋️ Modelos (tabelas)

class Categoria(db.Model):
    __tablename__ = 'Categorias'
    id_categoria = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), nullable=False)
    descricao = db.Column(db.Text)

class Servico(db.Model):
    __tablename__ = 'Servicos'
    id_servico = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text)
    preco = db.Column(db.Numeric(10, 2), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False, default=1)  # para aulas pode ser número de sessões
    id_categoria = db.Column(db.Integer, db.ForeignKey('Categorias.id_categoria'))
    categoria = db.relationship('Categoria', backref='servicos')

class Cliente(db.Model):
    __tablename__ = 'Clientes'
    id_cliente = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100))
    telefone = db.Column(db.String(20))
    endereco = db.Column(db.String(200))

class Pedido(db.Model):
    __tablename__ = 'Pedidos'
    id_pedido = db.Column(db.Integer, primary_key=True)
    id_cliente = db.Column(db.Integer, db.ForeignKey('Clientes.id_cliente'))
    data = db.Column(db.DateTime, default=db.func.current_timestamp())
    total = db.Column(db.Numeric(10, 2))
    cliente = db.relationship('Cliente', backref='pedidos')

class ItemPedido(db.Model):
    __tablename__ = 'Itens_Pedido'
    id_item = db.Column(db.Integer, primary_key=True)
    id_pedido = db.Column(db.Integer, db.ForeignKey('Pedidos.id_pedido'))
    id_servico = db.Column(db.Integer, db.ForeignKey('Servicos.id_servico'))
    quantidade = db.Column(db.Integer, nullable=False)
    preco_unit = db.Column(db.Numeric(10, 2), nullable=False)
    servico = db.relationship('Servico')
    pedido = db.relationship('Pedido')

# 🏠 Página inicial
@app.route('/')
def index():
    categorias = Categoria.query.all()
    return render_template('index.html', categorias=categorias)

# 💪 Exibir serviços de uma categoria
@app.route('/categoria/<int:id_categoria>')
def servicos_por_categoria(id_categoria):
    categoria = Categoria.query.get(id_categoria)
    servicos = Servico.query.filter_by(id_categoria=id_categoria).all()
    return render_template('servicos.html', categoria=categoria, servicos=servicos)

# 👤 Lista de clientes
@app.route('/clientes')
def clientes():
    clientes = Cliente.query.all()
    return render_template('clientes.html', clientes=clientes)

# 🛒 Pedidos
@app.route('/pedidos')
def pedidos():
    pedidos = Pedido.query.all()
    return render_template('pedidos.html', pedidos=pedidos)

# ➕ Adicionar serviço (exemplo)
@app.route('/add_servico', methods=['GET', 'POST'])
def add_servico():
    categorias = Categoria.query.all()
    if request.method == 'POST':
        nome = request.form['nome']
        preco = request.form['preco']
        quantidade = request.form['quantidade']
        descricao = request.form['descricao']
        id_categoria = request.form['id_categoria']
        novo = Servico(nome=nome, preco=preco, quantidade=quantidade, descricao=descricao, id_categoria=id_categoria)
        db.session.add(novo)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add_servico.html', categorias=categorias)

if __name__ == '__main__':
    app.run(debug=True)
