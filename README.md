# 🧩 Photo 3x4 — Plugin para GIMP 3 (Python 3 / GI)

**Autor:** William de O. Silva ([will1788](https://github.com/will1788))  
**Licença:** [MIT License](#licença)  
**LinkedIn:** [linkedin.com/in/william-de-oliveira-silva-b41618357](https://www.linkedin.com/in/william-de-oliveira-silva-b41618357)

---

## 📘 Descrição

**Photo 3x4** é um plugin desenvolvido em **Python 3** utilizando a biblioteca **GObject Introspection (GI)** para o **GIMP 3**.  
Ele cria automaticamente um **mosaico de retratos** (3×4 ou outro número de cópias entre 1 e 9) a partir de uma **seleção ativa** em uma imagem.  
Ideal para gerar **fotos de documento** ou **layouts de impressão múltipla** sobre fundo branco, com alta resolução (300 dpi).

---

## ⚙️ Instalação

### 🪟 Windows
Você pode instalar o plugin colocando o arquivo `plugin-3x4.py` em uma das seguintes pastas:

- `C:\Users\<NomeDoUsuário>\AppData\Roaming\GIMP\3.0\plug-ins`
- `C:\Program Files\GIMP 3\lib\gimp\3.0\plug-ins`
- ou qualquer pasta personalizada registrada como local de plug-ins no GIMP

> 💡 Dica: para confirmar o caminho exato no seu sistema, abra o GIMP 3 e vá em  
> **Editar > Preferências > Pastas > Plug-ins**.  
> Lá você verá todos os diretórios válidos onde o plugin pode ser instalado.

### 🐧 Linux
O local padrão costuma ser:
- `~/.config/GIMP/3.0/plug-ins/`
- ou `/usr/lib/gimp/3.0/plug-ins/` (para instalação global)

Da mesma forma, confirme em  
**Editar > Preferências > Pastas > Plug-ins**  
caso use uma distro com estrutura diferente.

### 🔧 Permissões
Certifique-se de que o arquivo está com **permissão de execução**:  
```bash
chmod +x plugin-3x4.py
```

---

## 🚀 Uso

1. Abra uma imagem no GIMP.  
2. Selecione a área que deseja repetir (use a ferramenta **Seleção Retangular**).  
   > O plugin **só funciona se houver uma seleção ativa** — isso evita copiar a imagem inteira.
3. Vá até o menu:  
   **Imagem > Extras > Photo 3x4**
4. Será exibida uma janela com um **controle deslizante** (1 a 9) para escolher quantas cópias deseja no mosaico.
5. O plugin criará (ou reutilizará) uma **imagem de trabalho de 3750 × 5000 px, 300 dpi, com fundo branco**.
6. A seleção será **copiada, redimensionada e replicada** nas posições corretas até formar o layout final.
7. Ao final, todas as camadas são **mescladas em uma única camada "foto"**, pronta para exportação e impressão.

---

## 🧠 Recursos e Skills

- Verifica automaticamente se há seleção ativa.  
- Interface interativa com controle deslizante (1 a 9 tiles).  
- Cria ou reutiliza uma imagem de trabalho padronizada (A4 / 300 dpi).  
- Duplica, redimensiona e posiciona automaticamente as cópias.  
- Mantém as camadas nomeadas e organizadas (`tile-0`, `tile-1`, ... → `foto`).  
- Suporte total ao **GIMP 3 / Python 3.12+ / GI**.  
- Código compatível com Linux e Windows.  
- Licença aberta (MIT) — livre para estudar, modificar e redistribuir.  

---

## 💡 Dicas e Observações

- Se o GIMP não reconhecer o plugin, verifique se:
  - O arquivo está marcado como executável.  
  - O cabeçalho (`#!/usr/bin/env python3`) está presente.  
  - O caminho nas Preferências do GIMP aponta corretamente para a pasta usada.  

- Para depuração, execute o GIMP via terminal:  
  ```bash
  gimp-3.0
  ```
  Assim, mensagens do `Gimp.message()` aparecerão no terminal.  

---

## 📬 Contato

👤 **William de O. Silva**  
📧 **will1788.dev@gmail.com**  
🔗 [GitHub @will1788](https://github.com/will1788)  
🔗 [LinkedIn](https://www.linkedin.com/in/william-de-oliveira-silva-b41618357)

---

## 📄 Licença

**MIT License** — Copyright (c) 2025 William de O. Silva

Permissão é concedida gratuitamente para usar, copiar, modificar e distribuir este software, com ou sem modificações, desde que o aviso de copyright e esta permissão sejam incluídos em todas as cópias.

O software é fornecido **“como está”**, sem garantia de qualquer tipo.

---

© 2025 — Photo 3x4 Plugin para GIMP 3 • Desenvolvido por William de O. Silva
