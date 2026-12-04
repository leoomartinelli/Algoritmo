# Desafio 2 - StockPy: Sistema de Gerenciamento de Estoque e Vendas
# Autor(a): Leonardo Martinelli de Oliveira Limas

import unicodedata
from decimal import Decimal, InvalidOperation

PERIODOS = ["Manhã", "Tarde", "Noite", "Madrugada"]
LINHA = "=" * 36


# ---------- Funções auxiliares ----------

def formatar_moeda(valor):
    """Recebe um valor e retorna o texto no formato R$ 1.234,56."""
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def chave_alfabetica(texto):
    """Retorna o texto sem acentos e em minúsculas, para ordenar corretamente."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(letra for letra in texto if not unicodedata.combining(letra))


def exibir_titulo(titulo):
    """Exibe o título recebido entre duas linhas."""
    print(LINHA)
    print(titulo)
    print(LINHA)


def ler_texto(mensagem):
    """Lê e retorna um texto não vazio."""
    while True:
        texto = input(mensagem).strip()
        if texto:
            return texto
        print("ERRO: este campo é obrigatório.")


def ler_inteiro(mensagem):
    """Lê e retorna um número inteiro."""
    while True:
        try:
            return int(input(mensagem))
        except ValueError:
            print("ERRO: informe um número inteiro.")


def ler_inteiro_minimo(mensagem, minimo):
    """Lê e retorna um inteiro maior ou igual ao mínimo."""
    numero = ler_inteiro(mensagem)
    while numero < minimo:
        print(f"ERRO: o valor deve ser maior ou igual a {minimo}.")
        numero = ler_inteiro(mensagem)
    return numero


def ler_preco(mensagem):
    """Lê e retorna um preço (Decimal) maior que zero, aceitando vírgula ou ponto."""
    while True:
        texto = input(mensagem).strip()
        if "," in texto:
            texto = texto.replace(".", "").replace(",", ".")
        try:
            preco = Decimal(texto)
            if preco > 0 and preco == round(preco, 2):
                return preco
            print("ERRO: o preço deve ser maior que zero e ter até 2 casas decimais.")
        except InvalidOperation:
            print("ERRO: informe um preço válido.")


def ler_categoria(mensagem, produtos):
    """Lê a categoria e retorna a grafia já cadastrada, se ela existir na lista."""
    categoria = ler_texto(mensagem)
    for produto in produtos:
        if chave_alfabetica(produto["categoria"]) == chave_alfabetica(categoria):
            return produto["categoria"]
    return categoria


def ler_periodo():
    """Lê o período comercial e retorna o índice da coluna na matriz (0 a 3)."""
    for i in range(len(PERIODOS)):
        print(f"{i + 1} - {PERIODOS[i]}")
    periodo = ler_inteiro("Período da venda: ")
    while periodo < 1 or periodo > len(PERIODOS):
        print("ERRO: período inexistente.")
        periodo = ler_inteiro("Período da venda: ")
    return periodo - 1


# ---------- Buscas e cálculos ----------

def buscar_produto(produtos, codigo):
    """Busca convencional: retorna o produto com o código informado ou None."""
    for produto in produtos:
        if produto["codigo"] == codigo:
            return produto
    return None


def buscar_produto_recursivo(produtos, codigo, indice):
    """Busca recursiva a partir do índice: retorna o produto ou None."""
    if indice >= len(produtos):
        return None
    if produtos[indice]["codigo"] == codigo:
        return produtos[indice]
    return buscar_produto_recursivo(produtos, codigo, indice + 1)


def selecionar_produto(produtos):
    """Pede um código e retorna o produto, ou None (com mensagem) se não existir."""
    produto = buscar_produto(produtos, ler_inteiro("Código do produto: "))
    if produto is None:
        print("ERRO: produto não encontrado.")
    return produto


def verificar_estoque(produto):
    """Retorna a situação do estoque do produto."""
    if produto["quantidade"] == 0:
        return "Sem estoque"
    elif produto["quantidade"] <= produto["minimo"]:
        return "Estoque baixo"
    else:
        return "Estoque adequado"


def produtos_em_alerta(produtos):
    """Retorna a lista de produtos com quantidade menor ou igual ao mínimo."""
    return [p for p in produtos if p["quantidade"] <= p["minimo"]]


def calcular_valor_estoque(produtos):
    """Retorna a soma de preço x quantidade de todos os produtos."""
    total = Decimal(0)
    for produto in produtos:
        total += produto["preco"] * produto["quantidade"]
    return total


def calcular_valor_estoque_recursivo(produtos, indice):
    """Retorna, por recursão, o valor do estoque a partir do índice."""
    if indice >= len(produtos):
        return Decimal(0)
    valor = produtos[indice]["preco"] * produtos[indice]["quantidade"]
    # a soma só é feita na volta, quando a próxima chamada retorna
    return valor + calcular_valor_estoque_recursivo(produtos, indice + 1)


def calcular_totais(vendas):
    """Retorna o faturamento, as unidades vendidas e o ticket médio das vendas."""
    faturamento = Decimal(0)
    unidades = 0
    for venda in vendas:
        faturamento += venda["valor"]
        unidades += venda["quantidade"]
    ticket = Decimal(0)
    if len(vendas) > 0:
        ticket = faturamento / len(vendas)
    return faturamento, unidades, ticket


def faturamento_produto(vendas, codigo):
    """Retorna o faturamento acumulado do produto com o código informado."""
    total = Decimal(0)
    for venda in vendas:
        if venda["codigo"] == codigo:
            total += venda["valor"]
    return total


def gerar_ranking(produtos):
    """Retorna uma nova lista com os produtos vendidos, do mais para o menos vendido."""
    vendidos = [p for p in produtos if p["vendidas"] > 0]
    return sorted(vendidos, key=lambda p: (-p["vendidas"], chave_alfabetica(p["nome"])))


def montar_matriz_vendas(produtos, vendas):
    """Retorna a matriz de unidades vendidas (linha = produto, coluna = período)."""
    matriz = []
    for produto in produtos:
        linha = [0] * len(PERIODOS)
        for venda in vendas:
            if venda["codigo"] == produto["codigo"]:
                linha[venda["periodo"]] += venda["quantidade"]
        matriz.append(linha)
    return matriz


def totais_por_periodo(matriz):
    """Retorna uma lista com a soma de cada coluna da matriz."""
    totais = [0] * len(PERIODOS)
    for linha in matriz:
        for j in range(len(PERIODOS)):
            totais[j] += linha[j]
    return totais


# ---------- Etapa 1 ----------

def cadastrar_produto(produtos):
    """Lê os dados de um produto e adiciona na lista."""
    exibir_titulo("CADASTRO DE PRODUTO")
    codigo = ler_inteiro_minimo("Código: ", 1)
    if buscar_produto(produtos, codigo) is not None:
        print("ERRO: já existe um produto com esse código.")
        return

    produto = {
        "codigo": codigo,
        "nome": ler_texto("Nome: "),
        "categoria": ler_categoria("Categoria: ", produtos),
        "preco": ler_preco("Preço unitário: R$ "),
        "quantidade": ler_inteiro_minimo("Quantidade inicial: ", 0),
        "minimo": ler_inteiro_minimo("Quantidade mínima: ", 0),
        "vendidas": 0,
    }
    produtos.append(produto)
    print("Produto cadastrado com sucesso!")


def listar_produtos(produtos):
    """Exibe todos os produtos em formato de tabela."""
    exibir_titulo("PRODUTOS CADASTRADOS")
    if not produtos:
        print("Nenhum produto cadastrado.")
        return

    print(f"{'Código':<8}{'Nome':<22}{'Categoria':<17}{'Preço':>14}"
          f"{'Qtd':>7}{'Mín':>7}  Situação")
    for p in produtos:
        print(f"{p['codigo']:<8}{p['nome'][:20]:<22}{p['categoria'][:15]:<17}"
              f"{formatar_moeda(p['preco']):>14}{p['quantidade']:>7}{p['minimo']:>7}"
              f"  {verificar_estoque(p)}")


def exibir_produto(produto):
    """Exibe todas as informações do produto recebido."""
    print(f"Código: {produto['codigo']}")
    print(f"Produto: {produto['nome']}")
    print(f"Categoria: {produto['categoria']}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Quantidade atual: {produto['quantidade']}")
    print(f"Estoque mínimo: {produto['minimo']}")
    print(f"Situação: {verificar_estoque(produto).upper()}")
    print(f"Unidades vendidas: {produto['vendidas']}")
    print(LINHA)


def consultar_produto(produtos):
    """Pede um código e exibe o produto correspondente."""
    exibir_titulo("CONSULTA DE PRODUTO")
    produto = selecionar_produto(produtos)
    if produto is not None:
        print(LINHA)
        exibir_produto(produto)


def registrar_entrada(produtos):
    """Adiciona a quantidade informada ao estoque de um produto."""
    exibir_titulo("ENTRADA NO ESTOQUE")
    produto = selecionar_produto(produtos)
    if produto is None:
        return

    quantidade = ler_inteiro("Quantidade recebida: ")
    if quantidade <= 0:
        print("ERRO: a quantidade deve ser maior que zero. Operação cancelada.")
        return

    anterior = produto["quantidade"]
    produto["quantidade"] += quantidade
    print(f"Quantidade anterior: {anterior}")
    print(f"Quantidade adicionada: {quantidade}")
    print(f"Novo saldo: {produto['quantidade']}")


def registrar_venda(produtos, vendas):
    """Registra uma venda, atualiza o estoque e exibe o comprovante."""
    exibir_titulo("REGISTRO DE VENDA")
    produto = selecionar_produto(produtos)
    if produto is None:
        return

    quantidade = ler_inteiro("Quantidade: ")
    if quantidade <= 0:
        print("ERRO: a quantidade deve ser maior que zero. Operação cancelada.")
        return
    if quantidade > produto["quantidade"]:
        print(f"ERRO: estoque insuficiente. Disponível: {produto['quantidade']}")
        return

    periodo = ler_periodo()
    valor = produto["preco"] * quantidade
    produto["quantidade"] -= quantidade
    produto["vendidas"] += quantidade
    vendas.append({
        "codigo": produto["codigo"],
        "quantidade": quantidade,
        "valor": valor,
        "periodo": periodo,
    })

    exibir_titulo("VENDA REALIZADA")
    print(f"Produto: {produto['nome']}")
    print(f"Quantidade: {quantidade}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Valor total: {formatar_moeda(valor)}")
    print(f"Período: {PERIODOS[periodo]}")
    print(f"Estoque restante: {produto['quantidade']}")
    print(LINHA)


def listar_estoque_baixo(produtos):
    """Exibe os produtos em situação de alerta."""
    exibir_titulo("PRODUTOS COM ESTOQUE BAIXO")
    if not produtos:
        print("Nenhum produto cadastrado.")
        return
    alerta = produtos_em_alerta(produtos)
    if not alerta:
        print("Não existem produtos em situação de alerta.")
        return

    print(f"{'Código':<8}{'Nome':<22}{'Qtd':>7}{'Mín':>7}  Situação")
    for p in alerta:
        print(f"{p['codigo']:<8}{p['nome'][:20]:<22}{p['quantidade']:>7}{p['minimo']:>7}"
              f"  {verificar_estoque(p)}")


def resumo_vendas(produtos, vendas):
    """Exibe os indicadores básicos de vendas."""
    exibir_titulo("RESUMO DE VENDAS")
    faturamento, unidades, ticket = calcular_totais(vendas)
    print(f"Total de produtos: {len(produtos)}")
    print(f"Total de vendas: {len(vendas)}")
    print(f"Unidades vendidas: {unidades}")
    print(f"Faturamento: {formatar_moeda(faturamento)}")
    if vendas:
        print(f"Ticket médio: {formatar_moeda(ticket)}")
    else:
        print("Ticket médio: nenhuma venda realizada")
    print(f"Produtos em alerta: {len(produtos_em_alerta(produtos))}")


# ---------- Etapa 2 ----------

def alterar_produto(produtos):
    """Altera nome, categoria, preço ou estoque mínimo de um produto."""
    exibir_titulo("ALTERAR PRODUTO")
    produto = selecionar_produto(produtos)
    if produto is None:
        return

    opcao = ""
    while opcao != "0":
        print(f"\n1 - Nome: {produto['nome']}")
        print(f"2 - Categoria: {produto['categoria']}")
        print(f"3 - Preço unitário: {formatar_moeda(produto['preco'])}")
        print(f"4 - Estoque mínimo: {produto['minimo']}")
        print("0 - Voltar")
        opcao = input("O que deseja alterar? ").strip()
        match opcao:
            case "1":
                produto["nome"] = ler_texto("Novo nome: ")
            case "2":
                outros = [p for p in produtos if p is not produto]
                produto["categoria"] = ler_categoria("Nova categoria: ", outros)
            case "3":
                produto["preco"] = ler_preco("Novo preço: R$ ")
            case "4":
                produto["minimo"] = ler_inteiro_minimo("Novo estoque mínimo: ", 0)
            case "0":
                print("Alteração finalizada.")
            case _:
                print("ERRO: opção inválida.")


def excluir_produto(produtos):
    """Exclui um produto sem vendas, após a confirmação do usuário."""
    exibir_titulo("EXCLUIR PRODUTO")
    produto = selecionar_produto(produtos)
    if produto is None:
        return
    if produto["vendidas"] > 0:
        print("ERRO: produto com histórico de vendas não pode ser excluído.")
        return

    resposta = input(f"Confirma a exclusão de {produto['nome']}? (S/N): ").strip().upper()
    if resposta == "S":
        produtos.remove(produto)
        print("Produto excluído com sucesso!")
    else:
        print("Exclusão cancelada.")


def exibir_matriz_vendas(produtos, vendas):
    """Exibe a matriz de vendas com os totais por produto e por período."""
    exibir_titulo("MATRIZ DE VENDAS")
    if not produtos:
        print("Nenhum produto cadastrado.")
        return

    matriz = montar_matriz_vendas(produtos, vendas)
    print(f"{'Código':<8}{'Produto':<22}", end="")
    for periodo in PERIODOS:
        print(f"{periodo:>11}", end="")
    print(f"{'Total':>9}")

    for i in range(len(matriz)):
        print(f"{produtos[i]['codigo']:<8}{produtos[i]['nome'][:20]:<22}", end="")
        for quantidade in matriz[i]:
            print(f"{quantidade:>11}", end="")
        print(f"{sum(matriz[i]):>9}")

    totais = totais_por_periodo(matriz)
    print(f"{'TOTAL':<30}", end="")
    for total in totais:
        print(f"{total:>11}", end="")
    print(f"{sum(totais):>9}")


def exibir_venda(titulo, venda, produtos):
    """Exibe em uma linha o valor, o produto e a quantidade da venda."""
    produto = buscar_produto(produtos, venda["codigo"])
    print(f"{titulo}: {formatar_moeda(venda['valor'])} "
          f"({produto['nome']}, {venda['quantidade']} un.)")


def analise_estatistica(produtos, vendas):
    """Exibe os indicadores estatísticos das vendas e do estoque."""
    exibir_titulo("ANÁLISE ESTATÍSTICA")
    if not produtos:
        print("Nenhum produto cadastrado.")
        return

    print(f"Valor do estoque: {formatar_moeda(calcular_valor_estoque(produtos))}")
    if not vendas:
        print("Nenhuma venda registrada.")
        return

    faturamento, unidades, ticket = calcular_totais(vendas)
    ranking = gerar_ranking(produtos)
    mais = ranking[0]
    menos = min(ranking, key=lambda p: (p["vendidas"], chave_alfabetica(p["nome"])))

    print(f"Faturamento total: {formatar_moeda(faturamento)}")
    print(f"Total de unidades vendidas: {unidades}")
    print(f"Ticket médio: {formatar_moeda(ticket)}")
    print(f"Produto mais vendido: {mais['nome']} ({mais['vendidas']} un.)")
    print(f"Produto menos vendido: {menos['nome']} ({menos['vendidas']} un.)")
    exibir_venda("Maior venda", max(vendas, key=lambda v: v["valor"]), produtos)
    exibir_venda("Menor venda", min(vendas, key=lambda v: v["valor"]), produtos)


def exibir_ranking(produtos, vendas):
    """Exibe o ranking dos produtos mais vendidos."""
    exibir_titulo("RANKING DE PRODUTOS")
    ranking = gerar_ranking(produtos)
    if not ranking:
        print("Nenhuma venda registrada.")
        return

    print(f"{'Pos':<5}{'Código':<8}{'Nome':<22}{'Categoria':<17}{'Vendidas':>9}{'Faturamento':>16}")
    for i in range(len(ranking)):
        p = ranking[i]
        faturamento = formatar_moeda(faturamento_produto(vendas, p["codigo"]))
        print(f"{i + 1:<5}{p['codigo']:<8}{p['nome'][:20]:<22}{p['categoria'][:15]:<17}"
              f"{p['vendidas']:>9}{faturamento:>16}")


def realizar_busca_recursiva(produtos):
    """Executa a busca recursiva e compara com a busca convencional."""
    exibir_titulo("BUSCA RECURSIVA")
    codigo = ler_inteiro("Código do produto: ")
    recursiva = buscar_produto_recursivo(produtos, codigo, 0)
    convencional = buscar_produto(produtos, codigo)

    if recursiva is None:
        print("Produto não encontrado (a busca retornou None).")
    else:
        print(LINHA)
        exibir_produto(recursiva)

    if recursiva is convencional:
        print("As buscas recursiva e convencional tiveram o mesmo resultado.")
    else:
        print("As buscas tiveram resultados diferentes.")


def exibir_valor_estoque_recursivo(produtos):
    """Exibe o valor do estoque calculado por recursão."""
    exibir_titulo("VALOR DO ESTOQUE (RECURSIVO)")
    if not produtos:
        print("Nenhum produto cadastrado.")
        return
    total = calcular_valor_estoque_recursivo(produtos, 0)
    print(f"Valor estimado do estoque: {formatar_moeda(total)}")


def relatorio_consolidado(produtos, vendas):
    """Exibe o relatório gerencial com todos os indicadores."""
    exibir_titulo("RELATÓRIO CONSOLIDADO")
    faturamento, unidades, ticket = calcular_totais(vendas)

    # soma o faturamento de cada categoria
    categorias = {}
    disponiveis = 0
    for p in produtos:
        disponiveis += p["quantidade"]
        valor = faturamento_produto(vendas, p["codigo"])
        categorias[p["categoria"]] = categorias.get(p["categoria"], 0) + valor

    print(f"Produtos cadastrados: {len(produtos)}")
    print(f"Categorias existentes: {len(categorias)}")
    print(f"Unidades disponíveis: {disponiveis}")
    print(f"Unidades vendidas: {unidades}")
    print(f"Operações de venda: {len(vendas)}")
    print(f"Faturamento acumulado: {formatar_moeda(faturamento)}")
    print(f"Ticket médio: {formatar_moeda(ticket)}")
    print(f"Valor estimado do estoque: {formatar_moeda(calcular_valor_estoque(produtos))}")
    print(f"Produtos com estoque baixo: {len(produtos_em_alerta(produtos))}")

    if not vendas:
        print("Nenhuma venda registrada para calcular os destaques.")
        return

    # o sinal negativo deixa o maior valor primeiro e o nome desempata
    ranking = gerar_ranking(produtos)
    maior_produto = min(ranking, key=lambda p: (-faturamento_produto(vendas, p["codigo"]),
                                                chave_alfabetica(p["nome"])))
    maior_categoria = min(categorias, key=lambda c: (-categorias[c], chave_alfabetica(c)))
    totais = totais_por_periodo(montar_matriz_vendas(produtos, vendas))
    maior_periodo = totais.index(max(totais))

    print(f"Produto mais vendido: {ranking[0]['nome']}")
    print(f"Produto com maior faturamento: {maior_produto['nome']}")
    print(f"Categoria com maior faturamento: {maior_categoria}")
    print(f"Período com mais vendas: {PERIODOS[maior_periodo]} ({totais[maior_periodo]} un.)")


# ---------- Programa principal ----------

def exibir_menu():
    """Exibe o menu principal e retorna a opção digitada."""
    print()
    exibir_titulo("STOCKPY | MENU PRINCIPAL")
    print("1 - Cadastrar produto")
    print("2 - Listar produtos")
    print("3 - Consultar produto")
    print("4 - Registrar entrada no estoque")
    print("5 - Registrar venda")
    print("6 - Consultar produtos com estoque baixo")
    print("7 - Consultar resumo de vendas")
    print("8 - Alterar cadastro de produto")
    print("9 - Excluir produto")
    print("10 - Visualizar matriz de vendas")
    print("11 - Consultar análise estatística")
    print("12 - Consultar ranking de produtos")
    print("13 - Realizar busca recursiva")
    print("14 - Calcular valor do estoque por recursão")
    print("15 - Gerar relatório consolidado")
    print("0 - Encerrar aplicação")
    return input("Informe a opção desejada: ").strip()


def main():
    """Controla o menu e guarda os dados em memória."""
    produtos = []
    vendas = []
    opcao = ""

    while opcao != "0":
        opcao = exibir_menu()
        print()
        match opcao:
            case "1":
                cadastrar_produto(produtos)
            case "2":
                listar_produtos(produtos)
            case "3":
                consultar_produto(produtos)
            case "4":
                registrar_entrada(produtos)
            case "5":
                registrar_venda(produtos, vendas)
            case "6":
                listar_estoque_baixo(produtos)
            case "7":
                resumo_vendas(produtos, vendas)
            case "8":
                alterar_produto(produtos)
            case "9":
                excluir_produto(produtos)
            case "10":
                exibir_matriz_vendas(produtos, vendas)
            case "11":
                analise_estatistica(produtos, vendas)
            case "12":
                exibir_ranking(produtos, vendas)
            case "13":
                realizar_busca_recursiva(produtos)
            case "14":
                exibir_valor_estoque_recursivo(produtos)
            case "15":
                relatorio_consolidado(produtos, vendas)
            case "0":
                print("Sistema encerrado. Até logo!")
            case _:
                print("ERRO: opção inválida! Escolha uma opção de 0 a 15.")

        if opcao != "0":
            input("\nPressione Enter para continuar...")


if __name__ == "__main__":
    main()
