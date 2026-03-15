from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QVector3D
import OpenGL.GL as gl
import OpenGL.GLU as glu
import numpy as np
from typing import Optional  
from core.scene import Scene  
from collections import deque  # Pour stocker positions trace

class ViewportGL(QOpenGLWidget):

    def __init__(self, parent=None, scene: Optional[Scene] = None):
        super().__init__(parent)
        
        self.scene = scene
        
        # Caméra
        self.camera_distance = 12.0
        self.camera_rotation_x = 30.0
        self.camera_rotation_y = 45.0
        
        # Timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(16)
        
        # Souris
        self.last_mouse_pos = None
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        
        # Grille
        self.grid_size = 10
        self.grid_divisions = 20
        
        # ← TRACE : historique positions (max 200 points)
        self.trajectory = deque(maxlen=200)
        self.show_trajectory = True







    def initializeGL(self):
        gl.glClearColor(0.12, 0.12, 0.14, 1.0)
        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glDepthFunc(gl.GL_LESS)
        gl.glEnable(gl.GL_LINE_SMOOTH)
        gl.glHint(gl.GL_LINE_SMOOTH_HINT, gl.GL_NICEST)
        print("OpenGL initialisé")
    
    def paintGL(self):

        
        gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
        self.setup_camera()
        self.draw_grid()
        self.draw_axes()
        
        # ← AJOUTER : dessiner corps physiques
        if self.scene:
            self.draw_bodies()
    
    def resizeGL(self, width, height):
        if height == 0:
            height = 1
        
        gl.glViewport(0, 0, width, height)
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glLoadIdentity()
        aspect = width / height
        glu.gluPerspective(45.0, aspect, 0.1, 100.0)  # ← glu.
        gl.glMatrixMode(gl.GL_MODELVIEW)
    
    def setup_camera(self):
        gl.glLoadIdentity()
        
        rot_x = np.radians(self.camera_rotation_x)
        rot_y = np.radians(self.camera_rotation_y)
        
        cam_x = self.camera_distance * np.cos(rot_x) * np.sin(rot_y)
        cam_y = self.camera_distance * np.sin(rot_x)
        cam_z = self.camera_distance * np.cos(rot_x) * np.cos(rot_y)
        
        glu.gluLookAt(  # ← glu.
            cam_x, cam_y, cam_z,
            0.0, 0.0, 0.0,
            0.0, 1.0, 0.0
        )
    
    def draw_grid(self):
        gl.glBegin(gl.GL_LINES)
        gl.glColor3f(0.3, 0.3, 0.35)
        
        step = self.grid_size / self.grid_divisions
        half = self.grid_size / 2
        
        for i in range(self.grid_divisions + 1):
            pos = -half + i * step
            gl.glVertex3f(pos, 0.0, -half)
            gl.glVertex3f(pos, 0.0, half)
            gl.glVertex3f(-half, 0.0, pos)
            gl.glVertex3f(half, 0.0, pos)
        
        gl.glEnd()
    
    def draw_axes(self):
        gl.glLineWidth(2.0)
        gl.glBegin(gl.GL_LINES)
        
        gl.glColor3f(1.0, 0.0, 0.0)
        gl.glVertex3f(0.0, 0.0, 0.0)
        gl.glVertex3f(1.0, 0.0, 0.0)
        
        gl.glColor3f(0.0, 1.0, 0.0)
        gl.glVertex3f(0.0, 0.0, 0.0)
        gl.glVertex3f(0.0, 1.0, 0.0)
        
        gl.glColor3f(0.0, 0.0, 1.0)
        gl.glVertex3f(0.0, 0.0, 0.0)
        gl.glVertex3f(0.0, 0.0, 1.0)
        
        gl.glEnd()
        gl.glLineWidth(1.0)


        
    
    def draw_bodies(self):
        for body in self.scene.bodies:
            state = body.get_state()
            pos = state['position']
            size = state['size']
            
            # ← STOCKER POUR TRACE
            if self.show_trajectory:
                self.trajectory.append(pos.copy())
            
            gl.glPushMatrix()
            gl.glTranslatef(pos[0], pos[1], pos[2])
            
            # Ombre au sol (carré gris transparent)
            self.draw_shadow(pos, size)
            
            # Cube plein
            self.draw_cube_solid(size)
            
            gl.glPopMatrix()
        
        # ← DESSINER TRACE
        if self.show_trajectory and len(self.trajectory) > 1:
            self.draw_trajectory()
    
    def draw_cube_solid(self, size: float):
        """Cube plein avec faces colorées"""
        s = size / 2
        
        # Faces du cube (6 faces, 2 triangles chacune)
        faces = [
            # Face avant (z = +s) - rouge
            ([0, 0, 1], [[-s,-s,s], [s,-s,s], [s,s,s], [-s,s,s]], [1,0.2,0.2]),
            # Face arrière (z = -s) - rouge foncé
            ([0, 0, -1], [[s,-s,-s], [-s,-s,-s], [-s,s,-s], [s,s,-s]], [0.7,0.1,0.1]),
            # Face droite (x = +s) - vert
            ([1, 0, 0], [[s,-s,s], [s,-s,-s], [s,s,-s], [s,s,s]], [0.2,1,0.2]),
            # Face gauche (x = -s) - vert foncé
            ([-1, 0, 0], [[-s,-s,-s], [-s,-s,s], [-s,s,s], [-s,s,-s]], [0.1,0.7,0.1]),
            # Face haut (y = +s) - bleu
            ([0, 1, 0], [[-s,s,s], [s,s,s], [s,s,-s], [-s,s,-s]], [0.2,0.2,1]),
            # Face bas (y = -s) - bleu foncé
            ([0, -1, 0], [[-s,-s,-s], [s,-s,-s], [s,-s,s], [-s,-s,s]], [0.1,0.1,0.7]),
        ]
        
        gl.glEnable(gl.GL_POLYGON_OFFSET_FILL)
        gl.glPolygonOffset(1.0, 1.0)
        
        for normal, vertices, color in faces:
            gl.glColor3f(*color)
            gl.glBegin(gl.GL_QUADS)
            gl.glNormal3f(*normal)
            for v in vertices:
                gl.glVertex3f(*v)
            gl.glEnd()
        
        gl.glDisable(gl.GL_POLYGON_OFFSET_FILL)
        
        # Arêtes blanches pour délimiter
        gl.glColor3f(1, 1, 1)
        gl.glLineWidth(1.5)
        gl.glBegin(gl.GL_LINES)
        edges = [
            [-s,-s,-s], [s,-s,-s], [s,-s,-s], [s,-s,s],
            [s,-s,s], [-s,-s,s], [-s,-s,s], [-s,-s,-s],
            [-s,s,-s], [s,s,-s], [s,s,-s], [s,s,s],
            [s,s,s], [-s,s,s], [-s,s,s], [-s,s,-s],
            [-s,-s,-s], [-s,s,-s], [s,-s,-s], [s,s,-s],
            [s,-s,s], [s,s,s], [-s,-s,s], [-s,s,s],
        ]
        for i in range(0, len(edges), 2):
            gl.glVertex3f(*edges[i])
            gl.glVertex3f(*edges[i+1])
        gl.glEnd()
        gl.glLineWidth(1.0)

    def draw_shadow(self, pos, size):
        """Ombre projetée au sol"""
        if pos[1] < 0.01:  # Pas d'ombre si au sol
            return
        
        shadow_y = 0.01  # Légèrement au-dessus du sol
        alpha = max(0.1, 0.4 - pos[1] * 0.05)  # Plus foncé quand proche
        
        s = size / 2
        
        gl.glEnable(gl.GL_BLEND)
        gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
        
        gl.glColor4f(0, 0, 0, alpha)
        gl.glBegin(gl.GL_QUADS)
        gl.glVertex3f(pos[0]-s, shadow_y, pos[2]-s)
        gl.glVertex3f(pos[0]+s, shadow_y, pos[2]-s)
        gl.glVertex3f(pos[0]+s, shadow_y, pos[2]+s)
        gl.glVertex3f(pos[0]-s, shadow_y, pos[2]+s)
        gl.glEnd()
        
        gl.glDisable(gl.GL_BLEND)

    def draw_trajectory(self):
        """Ligne jaune suivant le parcours"""
        gl.glColor3f(1.0, 1.0, 0.0)  # Jaune
        gl.glLineWidth(2.0)
        gl.glBegin(gl.GL_LINE_STRIP)
        
        for pos in self.trajectory:
            gl.glVertex3f(pos[0], pos[1], pos[2])
        
        gl.glEnd()
        gl.glLineWidth(1.0)

    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            self.last_mouse_pos = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            self.last_mouse_pos = None
            self.setCursor(Qt.CursorShape.ArrowCursor)
    
    def mouseMoveEvent(self, event):
        if self.last_mouse_pos is None:
            return
        
        if event.buttons() & Qt.MouseButton.MiddleButton:
            dx = event.pos().x() - self.last_mouse_pos.x()
            dy = event.pos().y() - self.last_mouse_pos.y()
            
            self.camera_rotation_y += dx * 0.5
            self.camera_rotation_x += dy * 0.5
            self.camera_rotation_x = max(-89, min(89, self.camera_rotation_x))
            
            self.last_mouse_pos = event.pos()
            self.update()
    
    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        self.camera_distance *= 0.9 if delta > 0 else 1.1
        self.camera_distance = max(0.5, min(50.0, self.camera_distance))
        self.update()