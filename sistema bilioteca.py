# ==============================================================================
# SEÇÃO 1: IMPORTAÇÕES E CONFIGURAÇÕES INICIAIS
# ==============================================================================
import os
import tkinter as tk
from tkinter import ttk, messagebox

# Caminho do arquivo de texto usado como banco de dados simples
ARQUIVO_BANCO = "biblioteca.txt"


# ==============================================================================
# SEÇÃO 2: FUNÇÕES AUXILIARES E VALIDAÇÕES DE BANCO DE DADOS
# ==============================================================================

def obter_proximo_id():
    """Lê o arquivo para encontrar o maior ID cadastrado e gera o próximo número sequencial."""
    if not os.path.exists(ARQUIVO_BANCO):
        return 1
    max_id = 0
    try:
        with open(ARQUIVO_BANCO, "r", encoding="utf-8") as file:
            for linha in file:
                linha_limpa = linha.strip()
                if linha_limpa:
                    dados = linha_limpa.split(";")
                    # Garante que o ID da linha seja um número inteiro válido
                    if dados and dados[0].isdigit():
                        current_id = int(dados[0])
                        if current_id > max_id:
                            max_id = current_id
        return max_id + 1
    except Exception:
        return 1

def isbn_ja_cadastrado(isbn_procurado, id_atual=None):
    """Garante a regra de negócio: não permite dois livros diferentes com o mesmo ISBN."""
    if not os.path.exists(ARQUIVO_BANCO):
        return False
    try:
        with open(ARQUIVO_BANCO, "r", encoding="utf-8") as file:
            for linha in file:
                dados = linha.strip().split(";")
                if len(dados) >= 5:
                    reg_id, _, _, _, reg_isbn = dados[0], dados[1], dados[2], dados[3], dados[4]
                    # Ignora a checagem se for o próprio livro durante uma atualização
                    if reg_isbn == isbn_procurado and reg_id != str(id_atual):
                        return True
    except Exception:
        pass
    return False

def validar_campos(titulo, autor, ano, isbn, id_atual=None):
    """Função central para tratar todas as regras de validação de entradas do usuário."""
    # 1. Verifica se há campos vazios
    if not titulo or not autor or not ano or not isbn:
        messagebox.showwarning("Aviso", "Preencha todos os campos obrigatórios!")
        return False

    # 2. Impede o uso de ponto e vírgula (evita corromper o arquivo TXT)
    if ";" in titulo or ";" in autor or ";" in ano or ";" in isbn:
        messagebox.showerror("Caractere Inválido", "Nenhum campo pode conter o caractere ponto e vírgula (;)!")
        return False

    # 3. Validação do Ano (Apenas dígitos de 2 a 4 caracteres)
    if not ano.isdigit() or not (2 <= len(ano) <= 4):
        messagebox.showerror("Erro no Ano", "O ano deve conter apenas números (de 2 a 4 dígitos)!")
        return False

    # 4. Validação do ISBN (Estritamente numérico)
    if not isbn.isdigit():
        messagebox.showerror("Erro no ISBN", "O ISBN deve conter APENAS números, sem letras, traços ou símbolos!")
        return False

    # 5. Validação do tamanho do ISBN (Padrão de 10 a 13 dígitos)
    if not (10 <= len(isbn) <= 13):
        messagebox.showerror("Erro no ISBN", "O ISBN deve ter entre 10 e 13 dígitos numéricos!")
        return False

    # 6. Unicidade de ISBN
    if isbn_ja_cadastrado(isbn, id_atual=id_atual):
        messagebox.showerror("Erro no ISBN", f"O ISBN '{isbn}' já está cadastrado em outro livro!")
        return False

    return True

def carregar_tabela(termo_busca=""):
    """Lê o arquivo TXT e preenche a tabela visual (Treeview), tratando erros e ignorando linhas corrompidas."""
    for item in tree.get_children():
        tree.delete(item)
        
    if not os.path.exists(ARQUIVO_BANCO):
        return

    try:
        with open(ARQUIVO_BANCO, "r", encoding="utf-8") as file:
            for linha in file:
                dados = linha.strip().split(";")
                if len(dados) >= 5:
                    reg_id, titulo, autor, ano, isbn = dados[0], dados[1], dados[2], dados[3], dados[4]
                    
                    # Filtro de pesquisa por Título ou ISBN
                    if termo_busca:
                        if (termo_busca.lower() not in titulo.lower() and 
                            termo_busca.lower() not in isbn.lower()):
                            continue
                            
                    tree.insert("", "end", values=(reg_id, titulo, autor, ano, isbn))
    except Exception as e:
        messagebox.showerror("Erro de Leitura", f"Erro ao carregar dados do arquivo: {e}")


# ==============================================================================
# SEÇÃO 3: OPERAÇÕES DO SISTEMA (CRUD)
# ==============================================================================

def limpar_campos():
    """Reseta todos os campos de texto do formulário."""
    entry_id.config(state="normal")
    entry_id.delete(0, tk.END)
    entry_id.config(state="readonly")
    entry_titulo.delete(0, tk.END)
    entry_autor.delete(0, tk.END)
    entry_ano.delete(0, tk.END)
    entry_isbn.delete(0, tk.END)

def selecionar_registro(event):
    """Puxa as informações da linha clicada na tabela e insere nos campos de entrada com tratamento de erros."""
    try:
        selected = tree.selection()
        if not selected:
            return
        valores = tree.item(selected[0], "values")
        if len(valores) < 5:
            return
        
        limpar_campos()
        entry_id.config(state="normal")
        entry_id.insert(0, valores[0])
        entry_id.config(state="readonly")
        entry_titulo.insert(0, valores[1])
        entry_autor.insert(0, valores[2])
        entry_ano.insert(0, valores[3])
        entry_isbn.insert(0, valores[4])
    except Exception as e:
        messagebox.showerror("Erro", f"Falha ao selecionar o livro na tabela: {e}")

def salvar_livro():
    """Valida as entradas e cria um novo registro no arquivo TXT."""
    titulo = entry_titulo.get().strip()
    autor = entry_autor.get().strip()
    ano = entry_ano.get().strip()
    isbn = entry_isbn.get().strip()

    # Aplica todas as validações antes de salvar
    if not validar_campos(titulo, autor, ano, isbn):
        return

    novo_id = obter_proximo_id()
    try:
        with open(ARQUIVO_BANCO, "a", encoding="utf-8") as file:
            file.write(f"{novo_id};{titulo};{autor};{ano};{isbn}\n")
        
        messagebox.showinfo("Sucesso", "Livro cadastrado com sucesso!")
        limpar_campos()
        carregar_tabela()
    except Exception as e:
        messagebox.showerror("Erro de Gravacao", f"Falha ao salvar no arquivo: {e}")

def atualizar_livro():
    """Atualiza as informações de um livro existente selecionado na tabela."""
    livro_id = entry_id.get().strip()
    if not livro_id:
        messagebox.showwarning("Aviso", "Selecione um livro na tabela para atualizar!")
        return

    titulo = entry_titulo.get().strip()
    autor = entry_autor.get().strip()
    ano = entry_ano.get().strip()
    isbn = entry_isbn.get().strip()

    # Aplica todas as validações informando o ID atual para permitir manter o mesmo ISBN do livro
    if not validar_campos(titulo, autor, ano, isbn, id_atual=livro_id):
        return

    try:
        linhas_atualizadas = []
        with open(ARQUIVO_BANCO, "r", encoding="utf-8") as file:
            for linha in file:
                dados = linha.strip().split(";")
                if dados and dados[0] == livro_id:
                    linhas_atualizadas.append(f"{livro_id};{titulo};{autor};{ano};{isbn}\n")
                else:
                    linhas_atualizadas.append(linha)

        with open(ARQUIVO_BANCO, "w", encoding="utf-8") as file:
            file.writelines(linhas_atualizadas)

        messagebox.showinfo("Sucesso", "Dados atualizados com sucesso!")
        limpar_campos()
        carregar_tabela()
    except Exception as e:
        messagebox.showerror("Erro de Atualizacao", f"Falha ao atualizar o arquivo: {e}")

def deletar_livro():
    """Remove o livro selecionado do arquivo TXT."""
    livro_id = entry_id.get().strip()
    if not livro_id:
        messagebox.showwarning("Aviso", "Selecione um livro na tabela para deletar!")
        return

    if messagebox.askyesno("Confirmar", "Deseja realmente remover este livro?"):
        try:
            linhas_restantes = []
            with open(ARQUIVO_BANCO, "r", encoding="utf-8") as file:
                for linha in file:
                    dados = linha.strip().split(";")
                    if dados and dados[0] != livro_id:
                        linhas_restantes.append(linha)

            with open(ARQUIVO_BANCO, "w", encoding="utf-8") as file:
                file.writelines(linhas_restantes)

            messagebox.showinfo("Sucesso", "Livro deletado!")
            limpar_campos()
            carregar_tabela()
        except Exception as e:
            messagebox.showerror("Erro ao Deletar", f"Falha ao remover registro: {e}")

def buscar_livro():
    """Dispara a busca tratando entradas de caracteres do usuário."""
    termo = entry_busca.get().strip()
    carregar_tabela(termo)

def resetar_base():
    """Esvazia o arquivo TXT após confirmação do usuário."""
    if messagebox.askyesno("Atenção", "Deseja apagar TODOS os livros cadastrados?"):
        try:
            with open(ARQUIVO_BANCO, "w", encoding="utf-8") as file:
                pass
            limpar_campos()
            carregar_tabela()
            messagebox.showinfo("Sucesso", "Base de dados zerada!")
        except Exception as e:
            messagebox.showerror("Erro ao Resetar", f"Erro ao esvaziar o arquivo: {e}")


# ==============================================================================
# SEÇÃO 4: CONSTRUÇÃO DA INTERFACE GRÁFICA (LAYOUT)
# ==============================================================================

janela = tk.Tk()
janela.title("Gerenciador de Biblioteca")
janela.geometry("780x520")
janela.resizable(False, False)

# 4.1 Barra de Título Azul (Topo)
header_frame = tk.Frame(janela, bg="#0088ff", height=50)
header_frame.pack(fill="x", side="top")

lbl_header = tk.Label(
    header_frame, text="Cadastro e Controle de Livros", 
    font=("Arial", 16, "bold"), fg="white", bg="#0088ff"
)
lbl_header.pack(side="left", padx=20, pady=10)

# 4.2 Painel Central de Conteúdo
main_frame = tk.Frame(janela, pady=10, padx=15)
main_frame.pack(fill="x")

# --- Formulário de Dados (Lado Esquerdo) ---
form_frame = tk.Frame(main_frame)
form_frame.grid(row=0, column=0, sticky="nw", padx=(0, 20))

tk.Label(form_frame, text="ID:").grid(row=0, column=0, sticky="w", pady=4)
entry_id = tk.Entry(form_frame, width=10, state="readonly")
entry_id.grid(row=0, column=1, sticky="w", pady=4)

tk.Label(form_frame, text="Título *").grid(row=1, column=0, sticky="w", pady=4)
entry_titulo = tk.Entry(form_frame, width=32)
entry_titulo.grid(row=1, column=1, pady=4)

tk.Label(form_frame, text="Autor *").grid(row=2, column=0, sticky="w", pady=4)
entry_autor = tk.Entry(form_frame, width=32)
entry_autor.grid(row=2, column=1, pady=4)

tk.Label(form_frame, text="Ano *").grid(row=3, column=0, sticky="w", pady=4)
entry_ano = tk.Entry(form_frame, width=32)
entry_ano.grid(row=3, column=1, pady=4)

tk.Label(form_frame, text="ISBN (Apenas Números) *").grid(row=4, column=0, sticky="w", pady=4)
entry_isbn = tk.Entry(form_frame, width=32)
entry_isbn.grid(row=4, column=1, pady=4)

# --- Painel de Ações e Pesquisa (Lado Direito) ---
right_frame = tk.Frame(main_frame)
right_frame.grid(row=0, column=1, sticky="ne")

# Campo de Busca
search_frame = tk.LabelFrame(right_frame, text=" Procurar Livro [Título / ISBN] ", padx=10, pady=5)
search_frame.pack(fill="x", pady=(0, 10))

entry_busca = tk.Entry(search_frame, width=20)
entry_busca.pack(side="left", padx=(0, 5))

btn_busca = tk.Button(search_frame, text="Procurar", command=buscar_livro)
btn_busca.pack(side="left")

# Botões de Controle Coloridos
btn_salvar = tk.Button(right_frame, text="SALVAR", bg="#28a745", fg="white", font=("Arial", 9, "bold"), width=18, command=salvar_livro)
btn_salvar.pack(pady=3)

btn_atualizar = tk.Button(right_frame, text="ATUALIZAR", bg="#007bff", fg="white", font=("Arial", 9, "bold"), width=18, command=atualizar_livro)
btn_atualizar.pack(pady=3)

btn_deletar = tk.Button(right_frame, text="DELETAR", bg="#dc3545", fg="white", font=("Arial", 9, "bold"), width=18, command=deletar_livro)
btn_deletar.pack(pady=3)

btn_resetar = tk.Button(right_frame, text="RESETAR BASE", bg="#6c757d", fg="white", font=("Arial", 9, "bold"), width=18, command=resetar_base)
btn_resetar.pack(pady=3)


# ==============================================================================
# SEÇÃO 5: TABELA VISUAL (TREEVIEW)
# ==============================================================================

table_frame = tk.LabelFrame(janela, text=" Tabela de Livros Cadastrados ", padx=10, pady=10)
table_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))

colunas = ("id", "titulo", "autor", "ano", "isbn")
tree = ttk.Treeview(table_frame, columns=colunas, show="headings", height=8)

# Cabeçalhos da Tabela
tree.heading("id", text="ID")
tree.heading("titulo", text="Título")
tree.heading("autor", text="Autor")
tree.heading("ano", text="Ano")
tree.heading("isbn", text="ISBN")

# Largura das Colunas
tree.column("id", width=40, anchor="center")
tree.column("titulo", width=250)
tree.column("autor", width=180)
tree.column("ano", width=80, anchor="center")
tree.column("isbn", width=140)

# Barra de Rolagem Lateral
scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)

tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Evento ao clicar em uma linha da tabela
tree.bind("<<TreeviewSelect>>", selecionar_registro)


# ==============================================================================
# SEÇÃO 6: INICIALIZAÇÃO
# ==============================================================================

carregar_tabela()
janela.mainloop()