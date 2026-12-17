from odoo import _, models
from odoo.exceptions import UserError
from odoo.tools.urls import urljoin as url_join


class SocialMedia(models.Model):
    _inherit = 'social.media'

    def _vx_missing_meta_app(self, label):
        raise UserError(_(
            "%(media)s connects through the VexaNext Meta app. Set its App ID and App Secret in "
            "Social Marketing > Configuration > Settings (\"Use your own %(media)s Account\") first.",
            media=label))

    def _vx_check_https(self, media_type):
        base_url = self.get_base_url()
        if not base_url.startswith('https://'):
            raise UserError(_(
                "Meta only accepts HTTPS redirect URIs that are listed in the app's Facebook Login settings. "
                "This database's base URL is %(base)s, so the login would fail. Connect the account from the "
                "production database instead (redirect URI %(uri)s must be registered in the Meta app).",
                base=base_url, uri=url_join(base_url, f'/social/{media_type}/start_auth_process')))

    def _add_facebook_accounts_from_iap(self):
        self._vx_missing_meta_app('Facebook')

    def _add_instagram_accounts_from_iap(self):
        self._vx_missing_meta_app('Instagram')

    def _add_facebook_accounts_from_configuration(self, facebook_app_id):
        self._vx_check_https('facebook')
        return super()._add_facebook_accounts_from_configuration(facebook_app_id)

    def _add_instagram_accounts_from_configuration(self, instagram_app_id):
        self._vx_check_https('instagram')
        return super()._add_instagram_accounts_from_configuration(instagram_app_id)
