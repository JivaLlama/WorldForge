"""
UIAdapter - Abstract interface for UI frameworks
Provides database-agnostic UI abstraction
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Callable


class UIAdapter(ABC):
    """Abstract interface for UI frameworks"""
    
    @abstractmethod
    def create_context(self):
        """Create UI context"""
        pass
    
    @abstractmethod
    def destroy_context(self):
        """Destroy UI context"""
        pass
    
    @abstractmethod
    def create_viewport(self, title: str, width: int, height: int):
        """Create main viewport"""
        pass
    
    @abstractmethod
    def setup_ui(self):
        """Setup UI framework"""
        pass
    
    @abstractmethod
    def show_viewport(self):
        """Show main viewport"""
        pass
    
    @abstractmethod
    def start_ui(self):
        """Start UI main loop"""
        pass
    
    @abstractmethod
    def create_window(self, label: str, width: int = None, height: int = None, 
                     x: int = None, y: int = None) -> Any:
        """Create a window"""
        pass
    
    @abstractmethod
    def add_menu(self, label: str, items: List[Dict]) -> Any:
        """Add menu to viewport"""
        pass
    
    @abstractmethod
    def add_menu_item(self, parent: Any, label: str, callback: Callable = None, 
                     shortcut: str = None) -> Any:
        """Add menu item"""
        pass
    
    @abstractmethod
    def add_button(self, parent: Any, label: str, callback: Callable = None, 
                  width: int = None, height: int = None) -> Any:
        """Add button"""
        pass
    
    @abstractmethod
    def add_text(self, parent: Any, text: str) -> Any:
        """Add text label"""
        pass
    
    @abstractmethod
    def add_input_text(self, parent: Any, label: str, default_value: str = "", 
                      callback: Callable = None, width: int = None) -> Any:
        """Add text input"""
        pass
    
    @abstractmethod
    def add_slider_float(self, parent: Any, label: str, default_value: float = 0.0,
                        min_value: float = 0.0, max_value: float = 1.0,
                        callback: Callable = None) -> Any:
        """Add float slider"""
        pass
    
    @abstractmethod
    def add_listbox(self, parent: Any, label: str, items: List[str],
                   callback: Callable = None, width: int = None, height: int = None) -> Any:
        """Add listbox"""
        pass
    
    @abstractmethod
    def add_table(self, parent: Any, label: str, headers: List[str],
                 callback: Callable = None, width: int = None, height: int = None) -> Any:
        """Add table"""
        pass
    
    @abstractmethod
    def show_dialog(self, title: str, message: str, buttons: List[str] = None) -> str:
        """Show dialog box"""
        pass
    
    @abstractmethod
    def show_file_dialog(self, title: str, default_path: str = "", 
                        file_types: List[str] = None) -> Optional[str]:
        """Show file dialog"""
        pass
    
    @abstractmethod
    def set_item_callback(self, item: Any, callback: Callable):
        """Set callback for UI item"""
        pass
    
    @abstractmethod
    def get_item_value(self, item: Any) -> Any:
        """Get value from UI item"""
        pass
    
    @abstractmethod
    def set_item_value(self, item: Any, value: Any):
        """Set value for UI item"""
        pass
    
    @abstractmethod
    def delete_item(self, item: Any):
        """Delete UI item"""
        pass
    
    @abstractmethod
    def is_item_visible(self, item: Any) -> bool:
        """Check if item is visible"""
        pass
    
    @abstractmethod
    def show_item(self, item: Any):
        """Show UI item"""
        pass
    
    @abstractmethod
    def hide_item(self, item: Any):
        """Hide UI item"""
        pass


class DearPyGUIAdapter(UIAdapter):
    """DearPyGUI implementation of UIAdapter"""
    
    def __init__(self):
        self.dpg = None
        self._import_dpg()
    
    def _import_dpg(self):
        """Import DearPyGUI"""
        try:
            import dearpygui.dearpygui as dpg
            self.dpg = dpg
        except ImportError:
            raise ImportError("DearPyGUI not installed. Install with: pip install dearpygui")
    
    def create_context(self):
        """Create DearPyGUI context"""
        self.dpg.create_context()
    
    def destroy_context(self):
        """Destroy DearPyGUI context"""
        self.dpg.destroy_context()
    
    def create_viewport(self, title: str, width: int, height: int):
        """Create DearPyGUI viewport"""
        self.dpg.create_viewport(title=title, width=width, height=height)
    
    def setup_ui(self):
        """Setup DearPyGUI"""
        self.dpg.setup_dearpygui()
    
    def show_viewport(self):
        """Show DearPyGUI viewport"""
        self.dpg.show_viewport()
    
    def start_ui(self):
        """Start DearPyGUI main loop"""
        self.dpg.start_dearpygui()
    
    def create_window(self, label: str, width: int = None, height: int = None, 
                     x: int = None, y: int = None) -> Any:
        """Create DearPyGUI window"""
        kwargs = {'label': label}
        if width is not None:
            kwargs['width'] = width
        if height is not None:
            kwargs['height'] = height
        if x is not None:
            kwargs['x'] = x
        if y is not None:
            kwargs['y'] = y
        
        return self.dpg.window(**kwargs)
    
    def add_menu(self, label: str, items: List[Dict]) -> Any:
        """Add DearPyGUI menu"""
        with self.dpg.menu_bar():
            with self.dpg.menu(label=label):
                for item in items:
                    if item.get('separator'):
                        self.dpg.add_separator()
                    else:
                        self.dpg.add_menu_item(
                            label=item['label'],
                            callback=item.get('callback'),
                            shortcut=item.get('shortcut')
                        )
    
    def add_menu_item(self, parent: Any, label: str, callback: Callable = None, 
                     shortcut: str = None) -> Any:
        """Add DearPyGUI menu item"""
        return self.dpg.add_menu_item(
            parent=parent,
            label=label,
            callback=callback,
            shortcut=shortcut
        )
    
    def add_button(self, parent: Any, label: str, callback: Callable = None, 
                  width: int = None, height: int = None) -> Any:
        """Add DearPyGUI button"""
        kwargs = {'parent': parent, 'label': label}
        if callback:
            kwargs['callback'] = callback
        if width is not None:
            kwargs['width'] = width
        if height is not None:
            kwargs['height'] = height
        
        return self.dpg.add_button(**kwargs)
    
    def add_text(self, parent: Any, text: str) -> Any:
        """Add DearPyGUI text"""
        return self.dpg.add_text(text, parent=parent)
    
    def add_input_text(self, parent: Any, label: str, default_value: str = "", 
                      callback: Callable = None, width: int = None) -> Any:
        """Add DearPyGUI text input"""
        kwargs = {
            'parent': parent,
            'label': label,
            'default_value': default_value
        }
        if callback:
            kwargs['callback'] = callback
        if width is not None:
            kwargs['width'] = width
        
        return self.dpg.add_input_text(**kwargs)
    
    def add_slider_float(self, parent: Any, label: str, default_value: float = 0.0,
                        min_value: float = 0.0, max_value: float = 1.0,
                        callback: Callable = None) -> Any:
        """Add DearPyGUI float slider"""
        kwargs = {
            'parent': parent,
            'label': label,
            'default_value': default_value,
            'min_value': min_value,
            'max_value': max_value
        }
        if callback:
            kwargs['callback'] = callback
        
        return self.dpg.add_slider_float(**kwargs)
    
    def add_listbox(self, parent: Any, label: str, items: List[str],
                   callback: Callable = None, width: int = None, height: int = None) -> Any:
        """Add DearPyGUI listbox"""
        kwargs = {
            'parent': parent,
            'label': label,
            'items': items
        }
        if callback:
            kwargs['callback'] = callback
        if width is not None:
            kwargs['width'] = width
        if height is not None:
            kwargs['height'] = height
        
        return self.dpg.add_listbox(**kwargs)
    
    def add_table(self, parent: Any, label: str, headers: List[str],
                 callback: Callable = None, width: int = None, height: int = None) -> Any:
        """Add DearPyGUI table"""
        kwargs = {
            'parent': parent,
            'label': label,
            'headers': headers
        }
        if callback:
            kwargs['callback'] = callback
        if width is not None:
            kwargs['width'] = width
        if height is not None:
            kwargs['height'] = height
        
        return self.dpg.add_table(**kwargs)
    
    def show_dialog(self, title: str, message: str, buttons: List[str] = None) -> str:
        """Show DearPyGUI dialog"""
        # DearPyGUI doesn't have built-in dialogs, so we'll use a simple window
        # In a real implementation, you'd create a modal dialog
        print(f"Dialog: {title} - {message}")
        return buttons[0] if buttons else "OK"
    
    def show_file_dialog(self, title: str, default_path: str = "", 
                        file_types: List[str] = None) -> Optional[str]:
        """Show DearPyGUI file dialog"""
        # DearPyGUI doesn't have built-in file dialogs
        # In a real implementation, you'd use tkinter.filedialog or similar
        print(f"File dialog: {title}")
        return None
    
    def set_item_callback(self, item: Any, callback: Callable):
        """Set DearPyGUI item callback"""
        self.dpg.set_item_callback(item, callback)
    
    def get_item_value(self, item: Any) -> Any:
        """Get DearPyGUI item value"""
        return self.dpg.get_value(item)
    
    def set_item_value(self, item: Any, value: Any):
        """Set DearPyGUI item value"""
        self.dpg.set_value(item, value)
    
    def delete_item(self, item: Any):
        """Delete DearPyGUI item"""
        self.dpg.delete_item(item)
    
    def is_item_visible(self, item: Any) -> bool:
        """Check if DearPyGUI item is visible"""
        return self.dpg.is_item_visible(item)
    
    def show_item(self, item: Any):
        """Show DearPyGUI item"""
        self.dpg.show_item(item)
    
    def hide_item(self, item: Any):
        """Hide DearPyGUI item"""
        self.dpg.hide_item(item)


class TkinterAdapter(UIAdapter):
    """Tkinter implementation of UIAdapter (placeholder)"""
    
    def __init__(self):
        self.tk = None
        self.root = None
        self._import_tkinter()
    
    def _import_tkinter(self):
        """Import Tkinter"""
        try:
            import tkinter as tk
            from tkinter import ttk, messagebox, filedialog
            self.tk = tk
            self.ttk = ttk
            self.messagebox = messagebox
            self.filedialog = filedialog
        except ImportError:
            raise ImportError("Tkinter not available")
    
    def create_context(self):
        """Create Tkinter context"""
        self.root = self.tk.Tk()
    
    def destroy_context(self):
        """Destroy Tkinter context"""
        if self.root:
            self.root.destroy()
    
    def create_viewport(self, title: str, width: int, height: int):
        """Create Tkinter viewport"""
        if self.root:
            self.root.title(title)
            self.root.geometry(f"{width}x{height}")
    
    def setup_ui(self):
        """Setup Tkinter"""
        pass  # Tkinter doesn't need explicit setup
    
    def show_viewport(self):
        """Show Tkinter viewport"""
        if self.root:
            self.root.deiconify()
    
    def start_ui(self):
        """Start Tkinter main loop"""
        if self.root:
            self.root.mainloop()
    
    # Placeholder implementations for Tkinter methods
    def create_window(self, label: str, width: int = None, height: int = None, 
                     x: int = None, y: int = None) -> Any:
        """Create Tkinter window (placeholder)"""
        return None
    
    def add_menu(self, label: str, items: List[Dict]) -> Any:
        """Add Tkinter menu (placeholder)"""
        return None
    
    def add_menu_item(self, parent: Any, label: str, callback: Callable = None, 
                     shortcut: str = None) -> Any:
        """Add Tkinter menu item (placeholder)"""
        return None
    
    def add_button(self, parent: Any, label: str, callback: Callable = None, 
                  width: int = None, height: int = None) -> Any:
        """Add Tkinter button (placeholder)"""
        return None
    
    def add_text(self, parent: Any, text: str) -> Any:
        """Add Tkinter text (placeholder)"""
        return None
    
    def add_input_text(self, parent: Any, label: str, default_value: str = "", 
                      callback: Callable = None, width: int = None) -> Any:
        """Add Tkinter text input (placeholder)"""
        return None
    
    def add_slider_float(self, parent: Any, label: str, default_value: float = 0.0,
                        min_value: float = 0.0, max_value: float = 1.0,
                        callback: Callable = None) -> Any:
        """Add Tkinter float slider (placeholder)"""
        return None
    
    def add_listbox(self, parent: Any, label: str, items: List[str],
                   callback: Callable = None, width: int = None, height: int = None) -> Any:
        """Add Tkinter listbox (placeholder)"""
        return None
    
    def add_table(self, parent: Any, label: str, headers: List[str],
                 callback: Callable = None, width: int = None, height: int = None) -> Any:
        """Add Tkinter table (placeholder)"""
        return None
    
    def show_dialog(self, title: str, message: str, buttons: List[str] = None) -> str:
        """Show Tkinter dialog"""
        if self.messagebox:
            return self.messagebox.showinfo(title, message)
        return "OK"
    
    def show_file_dialog(self, title: str, default_path: str = "", 
                        file_types: List[str] = None) -> Optional[str]:
        """Show Tkinter file dialog"""
        if self.filedialog:
            return self.filedialog.askopenfilename(
                title=title,
                initialdir=default_path,
                filetypes=file_types
            )
        return None
    
    def set_item_callback(self, item: Any, callback: Callable):
        """Set Tkinter item callback (placeholder)"""
        pass
    
    def get_item_value(self, item: Any) -> Any:
        """Get Tkinter item value (placeholder)"""
        return None
    
    def set_item_value(self, item: Any, value: Any):
        """Set Tkinter item value (placeholder)"""
        pass
    
    def delete_item(self, item: Any):
        """Delete Tkinter item (placeholder)"""
        pass
    
    def is_item_visible(self, item: Any) -> bool:
        """Check if Tkinter item is visible (placeholder)"""
        return True
    
    def show_item(self, item: Any):
        """Show Tkinter item (placeholder)"""
        pass
    
    def hide_item(self, item: Any):
        """Hide Tkinter item (placeholder)"""
        pass
