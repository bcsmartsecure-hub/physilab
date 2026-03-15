from typing import List, Optional
import numpy as np  
from PyQt6.QtCore import QTimer  # ← AJOUTER
from engine.physics.entities import RigidBody
from engine.physics.integrators import EulerIntegrator


class Scene:
    """Conteneur objets + boucle simulation"""
    
    def __init__(self):
        self.bodies: List[RigidBody] = []
        self.integrator = EulerIntegrator(dt=0.016)
        self.time: float = 0.0
        self.running: bool = False
        
        # Timer physique indépendant
        self.timer = QTimer()
        self.timer.timeout.connect(self.step)
        self.timer.start(16)  # 60 Hz
    

    
    def add_body(self, body: RigidBody) -> RigidBody:
        """Ajoute corps à la scène"""
        self.bodies.append(body)
        return body
    
    def remove_body(self, name: str):
        """Retire corps par nom"""
        self.bodies = [b for b in self.bodies if b.name != name]
    
    def step(self):
        """Un pas simulation (appelé 60x/seconde si running)"""
        if not self.running:
            return
        
        # Gravité sur tous les corps
        for body in self.bodies:
            body.apply_force([0.0, -9.81 * body.mass, 0.0])
            
            # Sol (y=0) : rebond simple
            if body.position[1] < body.size / 2:
                body.position[1] = body.size / 2
                body.velocity[1] *= -0.8  # perte énergie 20%
        
        # Intégration
        for body in self.bodies:
            self.integrator.step(body)
        
        self.time += self.integrator.dt
    
    def play(self):
        self.running = True
    
    def pause(self):
        self.running = False
    
    def reset(self):
        """Remet à zéro (positions initiales à sauvegarder plus tard)"""
        self.running = False
        self.time = 0.0
        for body in self.bodies:
            body.position = [0.0, 5.0, 0.0]  # hauteur initiale
            body.velocity = [0.0, 0.0, 0.0]
            body.acceleration = [0.0, 0.0, 0.0]
    
    def get_state(self):
        """Pour UI : temps, liste états corps"""
        return {
            'time': self.time,
            'bodies': [b.get_state() for b in self.bodies],
            'running': self.running
        }
    
    def step(self):
        if not self.running:
            return
        
        # Gravité (numpy array)
        for body in self.bodies:
            body.apply_force(np.array([0.0, -9.81 * body.mass, 0.0]))
            
            # Sol rebond
            if body.position[1] < body.size / 2:
                body.position[1] = body.size / 2
                body.velocity[1] *= -0.8
        
        for body in self.bodies:
            self.integrator.step(body)
        
        self.time += self.integrator.dt