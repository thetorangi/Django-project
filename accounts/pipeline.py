import logging

logger = logging.getLogger(__name__)


def save_profile_picture(backend, user, response, *args, **kwargs):
    """
    Custom pipeline step that runs after social auth creates or links a user.
    Grabs the avatar URL from Google/Facebook and saves it to our user record.
    We skip this if the user already has a photo set — don't want to overwrite
    something they uploaded manually.
    """
    if user.photo or user.photo_url:
        return

    picture_url = None

    if backend.name == 'google-oauth2':
        picture_url = response.get('picture')

    elif backend.name == 'facebook':
        try:
            picture_url = response.get('picture', {}).get('data', {}).get('url')
        except AttributeError:
            pass

    if picture_url:
        user.photo_url = picture_url
        user.is_email_verified = True  # emails from OAuth providers are already verified
        user.save(update_fields=['photo_url', 'is_email_verified'])
        logger.info('Saved OAuth profile picture for user: %s', user.email)
