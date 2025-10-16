"""
Reusable UI widgets and components for WorldForge
"""
import dearpygui.dearpygui as dpg
from typing import List, Dict, Callable, Optional, Any
from .theme import Theme


class Widgets:
    """Collection of reusable UI widgets"""
    
    @staticmethod
    def create_entity_table(tag: str, columns: List[Dict], data: List[Dict], 
                           on_select_callback: Optional[Callable] = None,
                           on_double_click: Optional[Callable] = None,
                           filterable: bool = True) -> str:
        """Create a table widget for displaying entities"""
        
        with dpg.group(tag=tag):
            # Filter input
            if filterable:
                with dpg.group(horizontal=True):
                    dpg.add_text("Filter:")
                    filter_input = dpg.add_input_text(
                        hint="Type to filter...",
                        width=200,
                        callback=lambda s, data: Widgets._filter_table(tag + "_table", data)
                    )
                    dpg.add_button(label="Clear", callback=lambda: dpg.set_value(filter_input, ""))
            
            # Table
            table_tag = tag + "_table"
            with dpg.table(
                tag=table_tag,
                header_row=True,
                resizable=True,
                policy=dpg.mvTable_SizingStretchProp,
                borders_innerH=True,
                borders_outerH=True,
                borders_innerV=True,
                borders_outerV=True
            ):
                # Create columns
                for col in columns:
                    dpg.add_table_column(label=col['label'], width_fixed=col.get('width_fixed', False))
                
                # Add data rows
                Widgets._populate_table(table_tag, data, on_select_callback, on_double_click)
        
        return table_tag
    
    @staticmethod
    def _populate_table(table_tag: str, data: List[Dict], 
                       on_select_callback: Optional[Callable] = None,
                       on_double_click: Optional[Callable] = None):
        """Populate table with data"""
        for i, row_data in enumerate(data):
            with dpg.table_row():
                for col_data in row_data.values():
                    if isinstance(col_data, str):
                        dpg.add_text(col_data)
                    elif isinstance(col_data, (int, float)):
                        dpg.add_text(str(col_data))
                    else:
                        dpg.add_text(str(col_data))
            
            # Add selection callback if provided
            if on_select_callback:
                dpg.add_item_activated_handler(
                    parent=table_tag,
                    callback=lambda s, data, user_data: on_select_callback(data, user_data),
                    user_data=row_data
                )
    
    @staticmethod
    def _filter_table(table_tag: str, filter_text: str):
        """Filter table rows based on text"""
        # This is a simplified filter - in a real implementation,
        # you'd want to rebuild the table with filtered data
        pass
    
    @staticmethod
    def create_markdown_editor(tag: str, save_callback: Optional[Callable] = None,
                             preview: bool = True) -> str:
        """Create a markdown editor with optional preview"""
        
        with dpg.group(tag=tag):
            # Toolbar
            with dpg.group(horizontal=True):
                dpg.add_button(label="Bold", callback=lambda: Widgets._insert_markdown(tag + "_input", "**", "**"))
                dpg.add_button(label="Italic", callback=lambda: Widgets._insert_markdown(tag + "_input", "*", "*"))
                dpg.add_button(label="Link", callback=lambda: Widgets._insert_markdown(tag + "_input", "[", "](url)"))
                dpg.add_button(label="Code", callback=lambda: Widgets._insert_markdown(tag + "_input", "`", "`"))
                if save_callback:
                    dpg.add_button(label="Save", callback=save_callback)
            
            # Editor and preview
            if preview:
                with dpg.group(horizontal=True):
                    # Editor
                    with dpg.child_window(width=400, height=300):
                        dpg.add_input_text(
                            tag=tag + "_input",
                            multiline=True,
                            height=280,
                            callback=lambda s, data: Widgets._update_preview(tag + "_preview", data)
                        )
                    
                    # Preview
                    with dpg.child_window(width=400, height=300):
                        dpg.add_text(tag=tag + "_preview", default_value="Preview will appear here...")
            else:
                dpg.add_input_text(
                    tag=tag + "_input",
                    multiline=True,
                    height=300
                )
        
        return tag + "_input"
    
    @staticmethod
    def _insert_markdown(input_tag: str, prefix: str, suffix: str):
        """Insert markdown formatting at cursor position"""
        # This would need to be implemented with proper cursor position handling
        pass
    
    @staticmethod
    def _update_preview(preview_tag: str, content: str):
        """Update markdown preview"""
        # This would need a markdown parser
        dpg.set_value(preview_tag, content)
    
    @staticmethod
    def create_file_picker_button(label: str, on_select_callback: Callable,
                                 file_types: str = ".*", directory: bool = False) -> str:
        """Create a file picker button"""
        
        def file_picker_callback(sender, app_data):
            on_select_callback(app_data['file_path_name'])
        
        button_tag = f"file_picker_{label.replace(' ', '_')}"
        
        if directory:
            dpg.add_button(
                tag=button_tag,
                label=label,
                callback=lambda: dpg.add_file_dialog(
                    directory_selector=True,
                    callback=file_picker_callback,
                    tag="file_dialog_" + button_tag
                )
            )
        else:
            dpg.add_button(
                tag=button_tag,
                label=label,
                callback=lambda: dpg.add_file_dialog(
                    default_filename="",
                    callback=file_picker_callback,
                    file_count=1,
                    modal=True,
                    directory_selector=False,
                    tag="file_dialog_" + button_tag
                )
            )
        
        return button_tag
    
    @staticmethod
    def create_property_form(tag: str, properties: List[Dict], 
                           on_change_callback: Optional[Callable] = None) -> str:
        """Create a form for editing entity properties"""
        
        with dpg.group(tag=tag):
            for prop in properties:
                prop_type = prop.get('type', 'text')
                prop_name = prop.get('name', '')
                prop_label = prop.get('label', prop_name)
                prop_value = prop.get('value', '')
                prop_options = prop.get('options', [])
                
                if prop_type == 'text':
                    dpg.add_input_text(
                        label=prop_label,
                        default_value=prop_value,
                        callback=on_change_callback,
                        user_data=prop_name
                    )
                elif prop_type == 'number':
                    dpg.add_input_int(
                        label=prop_label,
                        default_value=prop_value,
                        callback=on_change_callback,
                        user_data=prop_name
                    )
                elif prop_type == 'float':
                    dpg.add_input_float(
                        label=prop_label,
                        default_value=prop_value,
                        callback=on_change_callback,
                        user_data=prop_name
                    )
                elif prop_type == 'combo':
                    dpg.add_combo(
                        label=prop_label,
                        items=prop_options,
                        default_value=prop_value,
                        callback=on_change_callback,
                        user_data=prop_name
                    )
                elif prop_type == 'checkbox':
                    dpg.add_checkbox(
                        label=prop_label,
                        default_value=prop_value,
                        callback=on_change_callback,
                        user_data=prop_name
                    )
                elif prop_type == 'multiline':
                    dpg.add_input_text(
                        label=prop_label,
                        multiline=True,
                        height=100,
                        default_value=prop_value,
                        callback=on_change_callback,
                        user_data=prop_name
                    )
        
        return tag
    
    @staticmethod
    def create_status_bar(tag: str, items: List[Dict]) -> str:
        """Create a status bar with multiple items"""
        
        with dpg.group(tag=tag, horizontal=True):
            for item in items:
                if item.get('type') == 'text':
                    dpg.add_text(item.get('text', ''))
                elif item.get('type') == 'progress':
                    dpg.add_progress_bar(
                        default_value=item.get('value', 0),
                        width=item.get('width', 100)
                    )
                elif item.get('type') == 'button':
                    dpg.add_button(
                        label=item.get('label', ''),
                        callback=item.get('callback'),
                        width=item.get('width', 0)
                    )
                
                # Add separator if not last item
                if item != items[-1]:
                    dpg.add_separator()
        
        return tag
    
    @staticmethod
    def create_toolbar(tag: str, buttons: List[Dict]) -> str:
        """Create a toolbar with buttons"""
        
        # Create toolbar buttons directly without a group wrapper
        for button in buttons:
            button_type = button.get('type', 'button')
            
            if button_type == 'button':
                dpg.add_button(
                    label=button.get('label', ''),
                    callback=button.get('callback'),
                    width=button.get('width', 0)
                )
            elif button_type == 'separator':
                dpg.add_separator()
            elif button_type == 'text':
                dpg.add_text(button.get('text', ''))
            elif button_type == 'combo':
                dpg.add_combo(
                    items=button.get('items', []),
                    default_value=button.get('default', ''),
                    callback=button.get('callback'),
                    width=button.get('width', 0)
                )
            elif button_type == 'input':
                dpg.add_input_text(
                    hint=button.get('hint', ''),
                    callback=button.get('callback'),
                    width=button.get('width', 0)
                )
        
        return tag
    
    @staticmethod
    def create_modal(tag: str, title: str, content_callback: Callable,
                   on_ok: Optional[Callable] = None, on_cancel: Optional[Callable] = None) -> str:
        """Create a modal dialog"""
        
        def show_modal():
            with dpg.window(
                tag=tag,
                label=title,
                modal=True,
                no_close=True,
                width=400,
                height=300
            ):
                content_callback()
                
                with dpg.group(horizontal=True):
                    if on_ok:
                        dpg.add_button(label="OK", callback=lambda: [on_ok(), dpg.delete_item(tag)])
                    if on_cancel:
                        dpg.add_button(label="Cancel", callback=lambda: [on_cancel(), dpg.delete_item(tag)])
        
        return tag
    
    @staticmethod
    def create_tabs(tag: str, tabs: List[Dict]) -> str:
        """Create a tabbed interface"""
        
        with dpg.tab_bar(tag=tag):
            for tab in tabs:
                with dpg.tab(label=tab.get('label', '')):
                    tab.get('content_callback', lambda: None)()
        
        return tag
