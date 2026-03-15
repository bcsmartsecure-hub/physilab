from PyQt6.QtWidgets import (QMainWindow, QDockWidget, 
                             QWidget, QVBoxLayout, QLabel,
                             QToolBar, QPushButton)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QAction

# Import du viewport
from ui.viewport import ViewportGL

from core.scene import Scene  
from engine.physics.entities import RigidBody  

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PhysiLab 0.1")
        self.resize(1400, 900)
        
        # ← CRÉER SCÈNE + CUBE
        self.scene = Scene()
        cube = RigidBody('Cube', mass=1.0)
        cube.position[1] = 5.0  # hauteur 5m
        self.scene.add_body(cube)
        
        # ← PASSER SCÈNE AU VIEWPORT
        self.viewport = ViewportGL(scene=self.scene)
        self.setCentralWidget(self.viewport)
        
        self.create_toolbar()
        self.create_docks()
        self.create_menu()
    
    def create_toolbar(self):
        toolbar = QToolBar("Principal")
        self.addToolBar(toolbar)
        
        btn_play = QPushButton("▶ Play")
        btn_pause = QPushButton("⏸ Pause")
        btn_reset = QPushButton("↺ Reset")
        
        toolbar.addWidget(btn_play)
        toolbar.addWidget(btn_pause)
        toolbar.addWidget(btn_reset)
        toolbar.addSeparator()
        
        # ← CONNECTER À LA SCÈNE
        btn_play.clicked.connect(self.scene.play)
        btn_pause.clicked.connect(self.scene.pause)
        btn_reset.clicked.connect(self.scene.reset)
    
    def create_docks(self):
        # Gauche : Hiérarchie
        dock_left = QDockWidget("Hiérarchie", self)
        dock_left.setWidget(QLabel("Objets de la scène\n(pas encore implémenté)"))
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, dock_left)
        
        # Droite : Propriétés
        dock_right = QDockWidget("Propriétés", self)
        dock_right.setWidget(QLabel("Sélectionnez un objet\n(pas encore implémenté)"))
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock_right)
        
        # Bas : Timeline
        dock_bottom1 = QDockWidget("Timeline", self)
        timeline_widget = QWidget()
        tl_layout = QVBoxLayout(timeline_widget)
        tl_layout.addWidget(QLabel("t = 0.00 s"))
        tl_layout.addWidget(QLabel("[====|==========]"))
        dock_bottom1.setWidget(timeline_widget)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, dock_bottom1)
        
        # Bas : Graphes (tabifié)
        dock_bottom2 = QDockWidget("Graphes", self)
        dock_bottom2.setWidget(QLabel("Courbes temps réel\n(pas encore implémenté)"))
        self.tabifyDockWidget(dock_bottom1, dock_bottom2)
    
    def create_menu(self):
        menubar = self.menuBar()
        
        # Fichier
        file_menu = menubar.addMenu("Fichier")
        file_menu.addAction("Nouvelle expérience")
        file_menu.addAction("Ouvrir...")
        file_menu.addAction("Sauvegarder")
        file_menu.addSeparator()
        file_menu.addAction("Quitter", self.close)
        
        # Affichage
        view_menu = menubar.addMenu("Affichage")
        
        action_trace = view_menu.addAction("Trajectoire")
        action_trace.setCheckable(True)
        action_trace.setChecked(True)
        action_trace.triggered.connect(self.toggle_trajectory)
        
        # Simulation
        sim_menu = menubar.addMenu("Simulation")
        sim_menu.addAction("Démarrer", self.scene.play)
        sim_menu.addAction("Arrêter", self.scene.pause)
        sim_menu.addAction("Réinitialiser", self.scene.reset)

    def toggle_trajectory(self, checked):
        self.viewport.show_trajectory = checked
        if not checked:
            self.viewport.trajectory.clear()