# Projeto Final - Estruturas de Dados
# Tema 5: Gerenciamento de Biblioteca
#
#   Lista  -> leitores ativos
#   Fila   -> reservas de livros (FIFO)
#   Pilha  -> livros devolvidos aguardando triagem (LIFO)
#   Árvore -> acervo por áreas do conhecimento (dicionários aninhados)

from collections import deque
import os

NOME_ALUNO = "Natanael Antônio Dos Reis Santana"
RA_ALUNO = "251-002126"

ARQUIVO = "dados_sistema.txt"   # único arquivo de persistência
SEP = "|"                       # separador dos campos no arquivo

# Estruturas de dados (o sistema inicia totalmente vazio)
leitores = []      # LISTA: cada leitor é um dict {id, nome}
reservas = deque() # FILA: cada reserva é uma tupla (livro, id_do_leitor)
devolvidos = []    # PILHA: títulos dos livros; o topo é o último elemento
acervo = {}        # ÁRVORE: dicionários aninhados {área: {subárea: {}}}

ultimo_salvo = None  # linhas do último salvar/carregar (None = arquivo ainda não carregado)


# ----------------------------------------------------------------
# Leitura de entradas

def ler_texto(mensagem):
    # Lê um texto não vazio. Troca o separador '|' por '/' para não quebrar o arquivo.
    while True:
        texto = input(mensagem).strip().replace(SEP, "/")
        if texto != "":
            return texto
        print("Erro: o campo não pode ser vazio.")


def ler_inteiro(mensagem):
    # Repete até o usuário digitar um número inteiro.
    while True:
        try:
            return int(input(mensagem).strip())
        except ValueError:
            print("Erro: digite um número inteiro.")


def ler_caminho(mensagem):
    # Lê um caminho da árvore no formato 'Área > Subárea > Assunto'.
    while True:
        texto = ler_texto(mensagem)
        partes = [p.strip() for p in texto.split(">")]
        caminho = [p for p in partes if p != ""]
        if caminho:  # recusa entradas como ">" , que não têm nenhum nome
            return caminho
        print("Erro: caminho inválido.")


def confirmar(mensagem):
    # Devolve True somente se o usuário responder 'S'.
    return input(mensagem + " (S/N): ").strip().upper() == "S"


# ----------------------------------------------------------------
# LISTA - leitores

def buscar_leitor(id_leitor):
    # Busca linear pelo ID; devolve o dicionário do leitor ou None.
    for leitor in leitores:
        if leitor["id"] == id_leitor:
            return leitor
    return None


def leitor_tem_reserva(id_leitor):
    # Verdadeiro se algum item da fila de reservas pertence a esse leitor.
    for livro, id_reserva in reservas:
        if id_reserva == id_leitor:
            return True
    return False


def cadastrar_leitor():
    id_leitor = ler_texto("ID do leitor: ")
    if buscar_leitor(id_leitor) is not None:  # não permite IDs repetidos
        print("Erro: já existe um leitor com esse ID.")
        return
    nome = ler_texto("Nome do leitor: ")
    leitores.append({"id": id_leitor, "nome": nome})  # entra no fim da lista
    print("Leitor cadastrado com sucesso!")


def listar_leitores():
    if not leitores:
        print("Nenhum leitor cadastrado.")
        return
    for i, l in enumerate(leitores, start=1):
        print(f"{i}. ID: {l['id']} | Nome: {l['nome']}")
    print(f"Total: {len(leitores)} leitor(es).")


def atualizar_leitor():
    leitor = buscar_leitor(ler_texto("ID do leitor a atualizar: "))
    if leitor is None:
        print("Leitor não encontrado.")
        return
    print(f"Nome atual: {leitor['nome']}")
    leitor["nome"] = ler_texto("Novo nome: ")  # as reservas guardam só o ID, então acompanham o nome novo
    print("Leitor atualizado com sucesso!")


def remover_leitor():
    leitor = buscar_leitor(ler_texto("ID do leitor a remover: "))
    if leitor is None:
        print("Leitor não encontrado.")
        return
    if leitor_tem_reserva(leitor["id"]):  # evita reserva de um leitor que não existe mais
        print("Erro: o leitor tem reserva pendente. Atenda a reserva antes de removê-lo.")
        return
    leitores.remove(leitor)
    print("Leitor removido com sucesso!")


# ----------------------------------------------------------------
# FILA - reservas (FIFO)

def ja_reservou(livro, id_leitor, ignorar=-1):
    # Verdadeiro se o leitor já tem reserva desse livro (ignora a posição 'ignorar').
    for i, (l, id_reserva) in enumerate(reservas):
        if i != ignorar and l.lower() == livro.lower() and id_reserva == id_leitor:
            return True
    return False


def reservar_livro():
    leitor = buscar_leitor(ler_texto("ID do leitor que está reservando: "))
    if leitor is None:
        print("Erro: leitor não cadastrado. Cadastre-o primeiro.")
        return
    livro = ler_texto("Título do livro: ")
    if ja_reservou(livro, leitor["id"]):
        print("Erro: esse leitor já reservou esse livro.")
        return
    reservas.append((livro, leitor["id"]))  # append: entra no FIM da fila
    print(f"Reserva registrada. Posição na fila: {len(reservas)}")


def listar_reservas():
    if not reservas:
        print("A fila de reservas está vazia.")
        return
    for pos, (livro, id_leitor) in enumerate(reservas, start=1):
        nome = buscar_leitor(id_leitor)["nome"]  # o nome vem do cadastro, sempre atualizado
        print(f"{pos}º | Livro: {livro} | Leitor: {nome}")


def atualizar_reserva():
    # Altera o livro e/ou o leitor de uma reserva sem mudar a posição dela na fila.
    if not reservas:
        print("A fila de reservas está vazia.")
        return
    listar_reservas()
    pos = ler_inteiro("Posição da reserva a alterar: ")
    if pos < 1 or pos > len(reservas):
        print("Posição inválida.")
        return
    livro, id_leitor = reservas[pos - 1]  # a posição visível começa em 1; o índice, em 0
    novo_livro = input(f"Novo livro (ENTER mantém '{livro}'): ").strip().replace(SEP, "/")
    novo_id = input("ID do novo leitor (ENTER mantém o atual): ").strip().replace(SEP, "/")
    if novo_livro != "":
        livro = novo_livro
    if novo_id != "":
        if buscar_leitor(novo_id) is None:
            print("Leitor não encontrado. Mantendo o leitor anterior.")
        else:
            id_leitor = novo_id
    if ja_reservou(livro, id_leitor, ignorar=pos - 1):
        print("Erro: esse leitor já reservou esse livro. Nada foi alterado.")
        return
    reservas[pos - 1] = (livro, id_leitor)
    print("Reserva atualizada com sucesso!")


def atender_reserva():
    if not reservas:
        print("Não há reservas para atender.")
        return
    livro, id_leitor = reservas.popleft()  # popleft: sai do INÍCIO (quem reservou primeiro)
    nome = buscar_leitor(id_leitor)["nome"]
    print(f"Reserva atendida: '{livro}' liberado para {nome}.")


# ----------------------------------------------------------------
# PILHA - livros devolvidos (LIFO)

def devolver_livro():
    livro = ler_texto("Título do livro devolvido: ")
    devolvidos.append(livro)  # push: entra no TOPO (fim da lista)
    print("Livro colocado no topo da pilha de triagem.")


def listar_devolvidos():
    if not devolvidos:
        print("A pilha de devolvidos está vazia.")
        return
    # reversed: mostra do topo (último) para a base
    for i, livro in enumerate(reversed(devolvidos)):
        marca = "  <-- TOPO" if i == 0 else ""
        print(f"- {livro}{marca}")
    print(f"Total: {len(devolvidos)} livro(s).")


def atualizar_topo():
    # Só o topo pode ser alterado, respeitando o acesso LIFO.
    if not devolvidos:
        print("A pilha de devolvidos está vazia.")
        return
    print(f"Livro do topo: {devolvidos[-1]}")  # [-1] = último elemento = topo
    devolvidos[-1] = ler_texto("Novo título: ")
    print("Topo atualizado com sucesso!")


def triar_livro():
    if not devolvidos:
        print("Não há livros para triar.")
        return
    livro = devolvidos.pop()  # pop: sai do TOPO (último que chegou)
    print(f"Livro '{livro}' triado e enviado para a estante.")


# ----------------------------------------------------------------
# ÁRVORE - acervo (dicionários aninhados)

def navegar(caminho):
    # Desce na árvore seguindo o caminho; devolve o nó final ou None se não existir.
    no = acervo
    for parte in caminho:
        if parte not in no:
            return None
        no = no[parte]
    return no


def adicionar_no_acervo(caminho):
    # Cria os níveis que ainda não existem (setdefault não apaga o que já existe).
    no = acervo
    for parte in caminho:
        no = no.setdefault(parte, {})


def listar_acervo(no=None, nivel=0):
    # Recursivo: imprime cada nó e depois os filhos dele, com recuo por nível.
    if no is None:
        no = acervo
        if not acervo:
            print("O acervo está vazio.")
            return
    for nome, filhos in no.items():
        print("    " * nivel + "- " + nome)
        listar_acervo(filhos, nivel + 1)


def renomear_no(caminho, novo_nome):
    if navegar(caminho) is None:
        return False
    pai = navegar(caminho[:-1]) if len(caminho) > 1 else acervo
    antigo = caminho[-1]
    if novo_nome in pai and novo_nome != antigo:  # já existe um irmão com esse nome
        return False
    # Recria o nível trocando só o nome, para manter os filhos e a ordem.
    reconstruido = {}
    for chave, valor in pai.items():
        reconstruido[novo_nome if chave == antigo else chave] = valor
    pai.clear()
    pai.update(reconstruido)
    return True


def remover_no(caminho):
    if navegar(caminho) is None:
        return False
    pai = navegar(caminho[:-1]) if len(caminho) > 1 else acervo
    del pai[caminho[-1]]  # apaga o nó e toda a subárvore
    return True


def caminhos_folhas(no, prefixo=()):
    # Gera o caminho da raiz até cada folha (usado para gravar a árvore no arquivo).
    for nome, filhos in no.items():
        novo = prefixo + (nome,)
        if filhos:
            yield from caminhos_folhas(filhos, novo)
        else:
            yield novo


def menu_adicionar_no():
    print("Digite o caminho separado por '>'. Ex.: Ciências > Computação > Python")
    caminho = ler_caminho("Caminho: ")
    if navegar(caminho) is not None:
        print("Esse caminho já existe.")
        return
    adicionar_no_acervo(caminho)
    print("Caminho inserido no acervo!")


def menu_renomear_no():
    caminho = ler_caminho("Caminho do nó a renomear (ex.: Ciências > Computação): ")
    novo = ler_texto("Novo nome: ")
    if ">" in novo:  # '>' separa os níveis; um nome com '>' não poderia mais ser acessado
        print("Erro: o nome não pode conter '>'.")
        return
    if renomear_no(caminho, novo):
        print("Nó renomeado com sucesso!")
    else:
        print("Nó não encontrado ou nome já existente no mesmo nível.")


def menu_remover_no():
    caminho = ler_caminho("Caminho do nó a remover: ")
    if navegar(caminho) is None:
        print("Nó não encontrado.")
        return
    if confirmar("Isso remove também os filhos. Confirma?"):
        remover_no(caminho)
        print("Nó removido com sucesso!")
    else:
        print("Remoção cancelada.")


# ----------------------------------------------------------------
# PERSISTÊNCIA em arquivo TXT único

def gerar_linhas():
    # Monta as linhas do arquivo a partir do que está na memória.
    linhas = []
    for l in leitores:
        linhas.append(f"LISTA{SEP}{l['id']}{SEP}{l['nome']}")
    for livro, id_leitor in reservas:  # do início para o fim da fila
        linhas.append(f"FILA{SEP}{livro}{SEP}{id_leitor}")
    for livro in devolvidos:  # da base para o topo da pilha
        linhas.append(f"PILHA{SEP}{livro}")
    for caminho in caminhos_folhas(acervo):
        linhas.append(f"ARVORE{SEP}{SEP.join(caminho)}")
    return linhas


def ha_alteracoes_nao_salvas():
    # Compara a memória com o que foi salvo ou carregado por último.
    return gerar_linhas() != (ultimo_salvo or [])


def salvar_dados():
    # Devolve True se salvou. Sobrescreve dados_sistema.txt.
    global ultimo_salvo
    # Se o arquivo já existe e ainda não foi carregado, salvar apagaria os dados dele.
    if ultimo_salvo is None and os.path.exists(ARQUIVO):
        if not confirmar("O arquivo tem dados não carregados. Sobrescrever?"):
            print("Salvamento cancelado. Use a opção 6 para carregar antes.")
            return False
    linhas = gerar_linhas()
    try:
        with open(ARQUIVO, "w", encoding="utf-8") as f:
            for linha in linhas:
                f.write(linha + "\n")
    except OSError:  # sem permissão, disco cheio etc.
        print("Erro: não foi possível salvar o arquivo.")
        return False
    ultimo_salvo = linhas
    print(f"Dados salvos em '{ARQUIVO}'.")
    return True


def carregar_dados():
    # Limpa a memória e reconstrói as estruturas a partir do arquivo.
    global ultimo_salvo
    try:
        # "utf-8-sig" também aceita arquivos salvos com a marca BOM
        with open(ARQUIVO, "r", encoding="utf-8-sig") as f:
            linhas = f.readlines()
    except FileNotFoundError:
        print("Arquivo de dados ainda não existe. Salve os dados primeiro.")
        return
    except (OSError, UnicodeDecodeError):
        print("Erro: não foi possível ler o arquivo (use a codificação UTF-8).")
        return

    if ha_alteracoes_nao_salvas() and not confirmar("Alterações não salvas serão perdidas. Carregar?"):
        print("Carregamento cancelado.")
        return

    leitores.clear()
    reservas.clear()
    devolvidos.clear()
    acervo.clear()
    ignoradas = 0

    for linha in linhas:
        partes = linha.strip().split(SEP)
        tipo = partes[0]  # primeiro campo = identificador da estrutura

        if tipo == "LISTA" and len(partes) == 3 and buscar_leitor(partes[1]) is None:
            leitores.append({"id": partes[1], "nome": partes[2]})
        elif tipo == "FILA" and len(partes) == 3 and buscar_leitor(partes[2]) is not None:
            reservas.append((partes[1], partes[2]))  # o leitor precisa existir
        elif tipo == "PILHA" and len(partes) == 2:
            devolvidos.append(partes[1])  # gravada da base ao topo: o último lido vira o topo
        elif tipo == "ARVORE" and len(partes) >= 2:
            adicionar_no_acervo(partes[1:])
        elif linha.strip() != "":  # linha com problema (linhas em branco não contam)
            ignoradas += 1

    if ignoradas > 0:
        ultimo_salvo = None  # assim o salvar pede confirmação antes de apagar essas linhas
        print(f"Atenção: {ignoradas} linha(s) inválida(s) ignorada(s).")
    else:
        ultimo_salvo = gerar_linhas()
    print("Dados carregados com sucesso!")


# ----------------------------------------------------------------
# MENUS

def submenu(titulo, opcoes):
    # Mostra um submenu e executa a função da opção escolhida até voltar (0).
    while True:
        print(f"\n--- {titulo} ---")
        for numero, (texto, _) in opcoes.items():
            print(f"{numero}. {texto}")
        print("0. Voltar")
        escolha = input("Escolha: ").strip()
        if escolha == "0":
            return
        if escolha in opcoes:
            opcoes[escolha][1]()  # [1] é a função da opção; os parênteses a executam
        else:
            print("Opção inválida!")


def menu_leitores():
    submenu("LEITORES (LISTA)", {
        "1": ("Cadastrar leitor", cadastrar_leitor),
        "2": ("Listar leitores", listar_leitores),
        "3": ("Atualizar leitor", atualizar_leitor),
        "4": ("Remover leitor", remover_leitor),
    })


def menu_reservas():
    submenu("RESERVAS (FILA)", {
        "1": ("Reservar livro (entra no fim)", reservar_livro),
        "2": ("Listar fila de reservas", listar_reservas),
        "3": ("Atualizar reserva", atualizar_reserva),
        "4": ("Atender reserva (sai do início)", atender_reserva),
    })


def menu_devolvidos():
    submenu("DEVOLVIDOS (PILHA)", {
        "1": ("Devolver livro (push no topo)", devolver_livro),
        "2": ("Listar pilha", listar_devolvidos),
        "3": ("Atualizar livro do topo", atualizar_topo),
        "4": ("Triar livro (pop do topo)", triar_livro),
    })


def menu_acervo():
    submenu("ACERVO (ÁRVORE)", {
        "1": ("Adicionar área/assunto", menu_adicionar_no),
        "2": ("Listar acervo", listar_acervo),
        "3": ("Renomear nó", menu_renomear_no),
        "4": ("Remover nó", menu_remover_no),
    })


def menu_principal():
    print("=" * 60)
    print(f" Aluno: {NOME_ALUNO} | RA: {RA_ALUNO}")
    print(" Tema 5: Gerenciamento de Biblioteca")
    print("=" * 60)

    while True:
        print("\n===== MENU PRINCIPAL =====")
        print("1. Leitores (Lista)")
        print("2. Reservas (Fila)")
        print("3. Devolvidos (Pilha)")
        print("4. Acervo (Árvore)")
        print("5. Salvar dados")
        print("6. Carregar dados")
        print("0. Sair")
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            menu_leitores()
        elif opcao == "2":
            menu_reservas()
        elif opcao == "3":
            menu_devolvidos()
        elif opcao == "4":
            menu_acervo()
        elif opcao == "5":
            salvar_dados()
        elif opcao == "6":
            carregar_dados()
        elif opcao == "0":
            if ha_alteracoes_nao_salvas() and not confirmar("Há alterações não salvas. Sair mesmo assim?"):
                continue  # volta ao menu para o usuário salvar
            print("Encerrando o programa.")
            break
        else:
            print("Opção inválida! Escolha uma das opções do menu.")


if __name__ == "__main__":
    try:
        menu_principal()
    except (KeyboardInterrupt, EOFError):  # Ctrl+C ou fim da entrada
        print("\nPrograma encerrado. Dados não salvos foram descartados.")
