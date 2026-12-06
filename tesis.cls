% --- Lógica de watermark eliminada: ahora se define solo en main.tex ---
% ------------------------------------------------------
% tesis.cls - Clase personalizada para tesis UNSAM
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{tesis}[2026/02/14 Tesis Doctoral UNSAM]
\LoadClass[12pt,a4paper]{report}

% Paquetes recomendados
\RequirePackage{geometry}
\geometry{a4paper, left=3cm, right=2cm, top=3cm, bottom=2.5cm}
\RequirePackage{polyglossia}
\setmainlanguage{spanish}
%\RequirePackage[spanish, es-tabla]{babel}
\RequirePackage{fontspec} 
\RequirePackage{setspace}
\RequirePackage{hyperref}
\RequirePackage{csquotes}
\RequirePackage{graphicx}
\RequirePackage{booktabs}
\RequirePackage{caption}
\RequirePackage{subcaption}
\RequirePackage{amsmath,amssymb}
\RequirePackage{tikz}  % diagramas conceptuales: heredan la fuente y los tamaños del documento
\usetikzlibrary{positioning,fit,backgrounds,arrows.meta,calc,decorations.pathreplacing}
\RequirePackage{todonotes}
\RequirePackage{lipsum}
\RequirePackage{mdframed}
\setlength{\marginparwidth}{2cm} % Ajuste para todonotes
\RequirePackage[
  backend=biber,
  style=authoryear,      % ESTILO: Autor-Año (ejemplo, común en ciencias naturales). Modificar según la disciplina.
  maxcitenames=2,        % Si hay >2 autores, usa "et al." en el texto
  maxbibnames=99,        % Lista todos los autores en la bibliografía final
  uniquelist=false,      % Evita añadir iniciales en las citas para desambiguar
  giveninits=true,       % Iniciales para los nombres en lugar de nombre completo
  natbib=true            % Permite comandos \citet y \citep
]{biblatex}
\addbibresource{bibliography.bib}

\RequirePackage{fancyhdr}
\RequirePackage{xcolor}

% Definición de color para links (CMYK 50, 30, 10, 0)
\definecolor{colorUNSAM}{cmyk}{0.50, 0.30, 0.10, 0}

% Entorno para resaltar un párrafo con una barra vertical al margen izquierdo.
% Sobrio, sin fondo ni recuadro; seguro ante saltos de página. Uso:
%   \begin{destacado} ... \end{destacado}
\newmdenv[
  topline=false,
  bottomline=false,
  rightline=false,
  leftline=true,
  linewidth=2.5pt,
  linecolor=colorUNSAM,
  innerleftmargin=12pt,
  innerrightmargin=0pt,
  innertopmargin=2pt,
  innerbottommargin=2pt,
  skipabove=0.8\baselineskip,
  skipbelow=0.8\baselineskip
]{destacado}

% Configuración de encabezados y pies de página
\pagestyle{fancy}
\fancyhf{} % Limpiar encabezados y pies
\renewcommand{\chaptermark}[1]{\markboth{#1}{}} % Quitar el número del capítulo en el encabezado
\fancyhead[L]{\nouppercase{\leftmark}} % Nombre del capítulo a la izquierda
\fancyhead[R]{\thepage} % Número de página a la derecha
\setlength{\headheight}{15pt} % Ajuste para evitar warnings de fancyhdr

% Estilo de página para inicios de capítulo (plain)
\fancypagestyle{plain}{
  \fancyhf{}
  \fancyfoot[C]{\thepage} % Número de página al centro en el pie
  \renewcommand{\headrulewidth}{0pt}
}

% Hyperref config (colores en vez de recuadros)
\hypersetup{
	colorlinks=true,
	linkcolor=colorUNSAM,
	citecolor=colorUNSAM,
	urlcolor=colorUNSAM
}

% Marca de agua (Watermark)
\RequirePackage{draftwatermark}
\SetWatermarkText{} % Default: vacío
\SetWatermarkScale{1}

\newcommand{\draftwatermarkon}{%
	\SetWatermarkText{DRAFT}%
	\SetWatermarkScale{1}%
}
\newcommand{\draftwatermarkoff}{%
	\SetWatermarkText{}%
}

% Lógica de control centralizado para subfiles
% (Eliminada por complejidad innecesaria. Se controla manualmente en cada archivo)

% Estilo de capítulos
\renewcommand{\chaptername}{Capítulo}
\renewcommand{\contentsname}{Índice general}
\renewcommand{\listfigurename}{Índice de figuras}
\renewcommand{\listtablename}{Índice de tablas}

% Títulos de sección alineados a la izquierda (ragged right): replican los
% valores por defecto de report y añaden \raggedright, para que los títulos
% largos se partan en varias líneas en vez de desbordar el margen derecho
% (los encabezados justificados descartan el corte cuando la primera línea
% quedaría demasiado holgada). Los títulos de una sola línea no cambian.
\renewcommand\section{\@startsection{section}{1}{\z@}%
  {-3.5ex \@plus -1ex \@minus -.2ex}%
  {2.3ex \@plus.2ex}%
  {\normalfont\Large\bfseries\raggedright}}
\renewcommand\subsection{\@startsection{subsection}{2}{\z@}%
  {-3.25ex\@plus -1ex \@minus -.2ex}%
  {1.5ex \@plus .2ex}%
  {\normalfont\large\bfseries\raggedright}}
\renewcommand\subsubsection{\@startsection{subsubsection}{3}{\z@}%
  {-3.25ex\@plus -1ex \@minus -.2ex}%
  {1.5ex \@plus .2ex}%
  {\normalfont\normalsize\bfseries\raggedright}}

% Espaciado
\onehalfspacing

% Otros ajustes
\setlength{\parindent}{1.5em}
\setlength{\parskip}{0.5em}

% --- Comandos para definir los datos de la tesis ---
\newcommand{\titulo}[1]{\def\thetitulo{#1}}
\newcommand{\autor}[1]{\def\theautor{#1}}
\newcommand{\director}[1]{\def\thedirector{#1}}
\newcommand{\carrera}[1]{\def\thecarrera{#1}}
\newcommand{\universidad}[1]{\def\theuniversidad{#1}}
\newcommand{\fecha}[1]{\def\thefecha{#1}}

% --- Valores por defecto (se pisan en main.tex) ---
\titulo{Título de la Tesis}
\autor{Nombre del Autor}
\director{Nombre del Director}
\carrera{Carrera de la Tesis}
\universidad{Universidad Nacional de San Martín}
\fecha{\today}
