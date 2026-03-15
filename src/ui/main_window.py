from PyQt6.QtWidgets import (QMainWindow, QDockWidget, 
                             QWidget, QVBoxLayout, QLabel,
                             QToolBar, QPushButton)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QAction
import numpy as np  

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
    
    def create_toolbar(self):
        toolbar = QToolBar("Principal")
        self.addToolBar(toolbar)
        
        # ← MODE TOGGLE
        self.btn_mode = QPushButton("MODE: ÉDITION")
        self.btn_mode.setCheckable(True)
        self.btn_mode.setStyleSheet("background-color: #4CAF50; color: white;")
        self.btn_mode.clicked.connect(self.toggle_mode)
        toolbar.addWidget(self.btn_mode)
        toolbar.addSeparator()
        
        # Ajout objets (uniquement en mode édition)
        btn_add_cube = QPushButton("➕ Cube")
        btn_add_sphere = QPushButton("➕ Sphère")
        btn_delete = QPushButton("🗑 Supprimer")
        
        btn_add_cube.clicked.connect(self.add_cube)
        btn_add_sphere.clicked.connect(lambda: print("Sphère: à implémenter"))
        btn_delete.clicked.connect(self.delete_selected)
        
        toolbar.addWidget(btn_add_cube)
        toolbar.addWidget(btn_add_sphere)
        toolbar.addWidget(btn_delete)
        toolbar.addSeparator()
        
        # Contrôles simulation
        btn_play = QPushButton("▶ Play")
        btn_pause = QPushButton("⏸ Pause")
        btn_reset = QPushButton("↺ Reset")
        
        btn_play.clicked.connect(self.scene.play)
        btn_pause.clicked.connect(self.scene.pause)
        btn_reset.clicked.connect(self.reset_simulation)
        
        toolbar.addWidget(btn_play)
        toolbar.addWidget(btn_pause)
        toolbar.addWidget(btn_reset)
        
        self.toolbar_buttons = [btn_add_cube, btn_add_sphere, btn_delete, 
                               btn_play, btn_pause, btn_reset]

    def toggle_mode(self):
        """Bascule EDIT ↔ RUN"""
        if self.scene.mode == "EDIT":
            self.scene.set_mode("RUN")
            self.btn_mode.setText("MODE: SIMULATION")
            self.btn_mode.setStyleSheet("background-color: #f44336; color: white;")
            # Désactiver boutons édition
            for btn in self.toolbar_buttons[:3]:  # Ajout/suppr
                btn.setEnabled(False)
        else:
            self.scene.set_mode("EDIT")
            self.btn_mode.setText("MODE: ÉDITION")
            self.btn_mode.setStyleSheet("background-color: #4CAF50; color: white;")
            # Réactiver boutons édition
            for btn in self.toolbar_buttons:
                btn.setEnabled(True)
            self.viewport.selected_body = None  # Désélectionner

    def add_cube(self):
        """Ajoute cube à position aléatoire"""
        import random
        from engine.physics.entities import RigidBody
        
        cube = RigidBody(f'Cube_{len(self.scene.bodies)}', mass=1.0)
        cube.position = np.array([
            random.uniform(-3, 3),
            random.uniform(2, 5),
            random.uniform(-3, 3)
        ])
        self.scene.add_body(cube)
        self.viewport.selected_body = cube
        print(f"Ajouté: {cube.name} à {cube.position}")

    def delete_selected(self):
        """Supprime objet sélectionné"""
        if self.viewport.selected_body:
            name = self.viewport.selected_body.name
            self.scene.remove_body(name)
            self.viewport.selected_body = None
            print(f"Supprimé: {name}")

    def reset_simulation(self):
        """Reset complet"""
        self.scene.reset()
        self.viewport.trajectory.clear()
        if self.scene.mode == "RUN":
            self.toggle_mode()  # Retour édition

    def toggle_trajectory(self, checked):
        self.viewport.show_trajectory = checked
        if not checked:
            self.viewport.trajectory.clear()