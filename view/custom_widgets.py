from PyQt5.QtWidgets import QComboBox, QCompleter, QListView  # <--- Importante: Agrega QListView
from PyQt5.QtCore import Qt, QSortFilterProxyModel

class ExtendedComboBox(QComboBox):
    def __init__(self, parent=None):
        super(ExtendedComboBox, self).__init__(parent)
        
        self.setFocusPolicy(Qt.StrongFocus)
        self.setEditable(True)

        # Configurar el filtrado
        self.pFilterModel = QSortFilterProxyModel(self)
        self.pFilterModel.setFilterCaseSensitivity(Qt.CaseInsensitive)
        self.pFilterModel.setSourceModel(self.model())

        # Completador personalizado
        self.completer = QCompleter(self.pFilterModel, self)
        # Usamos PopupCompletion para que se sienta más natural
        self.completer.setCompletionMode(QCompleter.PopupCompletion)
        self.setCompleter(self.completer)

        # Conectar cambios de texto
        self.lineEdit().textEdited.connect(self.pFilterModel.setFilterFixedString)
        self.completer.activated.connect(self.on_completer_activated)

        # --- CORRECCIÓN AQUÍ ---
        # En lugar de QComboBox().view(), creamos una QListView nueva y persistente
        self.context_view = QListView()
        self.setView(self.context_view) 
        
        # Estilo interno
        self.view().setUniformItemSizes(True)
        self.view().setLayoutDirection(Qt.LeftToRight)

    def on_completer_activated(self, text):
        if text:
            index = self.findText(text)
            self.setCurrentIndex(index)
            # Emitir señal manualmente si es necesario, aunque setCurrentIndex suele bastar
            # self.activated[str].emit(self.itemText(index))

    def setModel(self, model):
        super(ExtendedComboBox, self).setModel(model)
        self.pFilterModel.setSourceModel(model)
        self.completer.setModel(self.pFilterModel)

    def setModelColumn(self, column):
        self.completer.setCompletionColumn(column)
        self.pFilterModel.setFilterKeyColumn(column)
        super(ExtendedComboBox, self).setModelColumn(column)