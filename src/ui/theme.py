"""
Dear PyGui theme configuration for WorldForge
Dark theme with consistent colors and styling
"""
import dearpygui.dearpygui as dpg


class Theme:
    """WorldForge theme configuration"""
    
    # Color palette
    COLORS = {
        # Primary colors
        'primary': [0.2, 0.6, 1.0, 1.0],      # Blue
        'primary_hover': [0.3, 0.7, 1.0, 1.0],
        'primary_active': [0.1, 0.5, 0.9, 1.0],
        
        # Secondary colors
        'secondary': [0.4, 0.4, 0.4, 1.0],    # Gray
        'secondary_hover': [0.5, 0.5, 0.5, 1.0],
        'secondary_active': [0.3, 0.3, 0.3, 1.0],
        
        # Status colors
        'success': [0.2, 0.8, 0.2, 1.0],      # Green
        'warning': [1.0, 0.6, 0.0, 1.0],      # Orange
        'error': [0.8, 0.2, 0.2, 1.0],        # Red
        'info': [0.2, 0.6, 1.0, 1.0],         # Blue
        
        # Map pin colors
        'pin_character': [0.2, 0.8, 0.2, 1.0],  # Green
        'pin_location': [0.2, 0.6, 1.0, 1.0],   # Blue
        'pin_custom': [1.0, 0.8, 0.0, 1.0],     # Yellow
        'pin_selected': [1.0, 0.2, 0.2, 1.0],   # Red
        
        # Dark theme colors
        'bg_primary': [0.1, 0.1, 0.1, 1.0],     # Dark background
        'bg_secondary': [0.15, 0.15, 0.15, 1.0], # Slightly lighter
        'bg_tertiary': [0.2, 0.2, 0.2, 1.0],    # Even lighter
        'text_primary': [0.9, 0.9, 0.9, 1.0],   # Light text
        'text_secondary': [0.7, 0.7, 0.7, 1.0], # Dimmed text
        'text_disabled': [0.5, 0.5, 0.5, 1.0],  # Disabled text
        
        # Border colors
        'border': [0.3, 0.3, 0.3, 1.0],
        'border_hover': [0.5, 0.5, 0.5, 1.0],
        'border_active': [0.2, 0.6, 1.0, 1.0],
    }
    
    @classmethod
    def setup_theme(cls):
        """Setup the WorldForge dark theme"""
        with dpg.theme() as theme_id:
            # Window styling
            with dpg.theme_component(dpg.mvAll):
                dpg.add_theme_color(dpg.mvThemeCol_WindowBg, cls.COLORS['bg_primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ChildBg, cls.COLORS['bg_secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_PopupBg, cls.COLORS['bg_secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_Border, cls.COLORS['border'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_BorderShadow, [0.0, 0.0, 0.0, 0.0], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_FrameBg, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_FrameBgHovered, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_FrameBgActive, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TitleBg, cls.COLORS['bg_secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TitleBgActive, cls.COLORS['bg_secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TitleBgCollapsed, cls.COLORS['bg_secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_MenuBarBg, cls.COLORS['bg_secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ScrollbarBg, cls.COLORS['bg_secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrab, cls.COLORS['secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrabHovered, cls.COLORS['secondary_hover'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ScrollbarGrabActive, cls.COLORS['secondary_active'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_CheckMark, cls.COLORS['primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_SliderGrab, cls.COLORS['primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_SliderGrabActive, cls.COLORS['primary_active'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_Button, cls.COLORS['secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, cls.COLORS['secondary_hover'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, cls.COLORS['secondary_active'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_Header, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_HeaderHovered, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_HeaderActive, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_Separator, cls.COLORS['border'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_SeparatorHovered, cls.COLORS['border_hover'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_SeparatorActive, cls.COLORS['border_active'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ResizeGrip, cls.COLORS['secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ResizeGripHovered, cls.COLORS['secondary_hover'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ResizeGripActive, cls.COLORS['secondary_active'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_Tab, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TabHovered, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TabActive, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TabUnfocused, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TabUnfocusedActive, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_PlotLines, cls.COLORS['primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_PlotLinesHovered, cls.COLORS['primary_hover'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_PlotHistogram, cls.COLORS['primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_PlotHistogramHovered, cls.COLORS['primary_hover'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TableHeaderBg, cls.COLORS['bg_tertiary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TableBorderStrong, cls.COLORS['border'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TableBorderLight, cls.COLORS['border'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TableRowBg, cls.COLORS['bg_primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TableRowBgAlt, cls.COLORS['bg_secondary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TextSelectedBg, cls.COLORS['primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_DragDropTarget, cls.COLORS['primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_NavHighlight, cls.COLORS['primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_NavWindowingHighlight, cls.COLORS['primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_NavWindowingDimBg, [0.0, 0.0, 0.0, 0.5], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_ModalWindowDimBg, [0.0, 0.0, 0.0, 0.5], category=dpg.mvThemeCat_Core)
                
                # Text colors
                dpg.add_theme_color(dpg.mvThemeCol_Text, cls.COLORS['text_primary'], category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_TextDisabled, cls.COLORS['text_disabled'], category=dpg.mvThemeCat_Core)
                
                # Spacing
                dpg.add_theme_style(dpg.mvStyleVar_WindowPadding, 8, 8, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_FramePadding, 4, 3, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_CellPadding, 4, 2, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_ItemSpacing, 8, 4, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_ItemInnerSpacing, 4, 4, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_IndentSpacing, 21, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_ScrollbarSize, 14, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_GrabMinSize, 10, category=dpg.mvThemeCat_Core)
                
                # Borders
                dpg.add_theme_style(dpg.mvStyleVar_FrameBorderSize, 0, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_TabBorderSize, 0, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_ChildBorderSize, 1, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_PopupBorderSize, 1, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_WindowBorderSize, 1, category=dpg.mvThemeCat_Core)
                
                # Rounding
                dpg.add_theme_style(dpg.mvStyleVar_FrameRounding, 3, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_ChildRounding, 3, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_PopupRounding, 3, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_ScrollbarRounding, 9, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_GrabRounding, 3, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_TabRounding, 4, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_WindowRounding, 3, category=dpg.mvThemeCat_Core)
        
        return theme_id
    
    @classmethod
    def create_button_theme(cls, color_type: str = 'primary'):
        """Create a themed button with specific color"""
        with dpg.theme() as theme_id:
            with dpg.theme_component(dpg.mvAll):
                if color_type == 'primary':
                    dpg.add_theme_color(dpg.mvThemeCol_Button, cls.COLORS['primary'], category=dpg.mvThemeCat_Core)
                    dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, cls.COLORS['primary_hover'], category=dpg.mvThemeCat_Core)
                    dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, cls.COLORS['primary_active'], category=dpg.mvThemeCat_Core)
                elif color_type == 'success':
                    dpg.add_theme_color(dpg.mvThemeCol_Button, cls.COLORS['success'], category=dpg.mvThemeCat_Core)
                    dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, [0.3, 0.9, 0.3, 1.0], category=dpg.mvThemeCat_Core)
                    dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, [0.1, 0.7, 0.1, 1.0], category=dpg.mvThemeCat_Core)
                elif color_type == 'error':
                    dpg.add_theme_color(dpg.mvThemeCol_Button, cls.COLORS['error'], category=dpg.mvThemeCat_Core)
                    dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, [0.9, 0.3, 0.3, 1.0], category=dpg.mvThemeCat_Core)
                    dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, [0.7, 0.1, 0.1, 1.0], category=dpg.mvThemeCat_Core)
                elif color_type == 'warning':
                    dpg.add_theme_color(dpg.mvThemeCol_Button, cls.COLORS['warning'], category=dpg.mvThemeCat_Core)
                    dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, [1.0, 0.7, 0.1, 1.0], category=dpg.mvThemeCat_Core)
                    dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, [0.8, 0.5, 0.0, 1.0], category=dpg.mvThemeCat_Core)
        
        return theme_id
    
    @classmethod
    def get_color(cls, color_name: str):
        """Get a color from the palette"""
        return cls.COLORS.get(color_name, [1.0, 1.0, 1.0, 1.0])
