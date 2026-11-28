from gdo.base.Method import Method
from gdo.core.GDT_Template import GDT_Template


class impressum(Method):
    """Public imprint; the operator supplies the contents in the template."""

    def gdo_execute(self):
        return GDT_Template().template('gdo_website', 'impressum.html', {})
