<?php
/**
 * Modulo contatti (plugin Contact Form 7).
 *
 * Il modulo è un normale modulo di CF7 (Contatto → Moduli di contatto), creato da
 * tools/seed-content.php con il contenuto di toninato_contact_form_definition().
 * Qui c'è il collegamento con il tema: il tag [_studio_email], da usare nei destinatari, prende
 * l'email da "Dati dell'attività" (se il cliente la cambia, il modulo la segue).
 *
 * Niente copia al mittente (c'era nel vecchio sito): senza un captcha (Turnstile o reCAPTCHA) il modulo
 * potrebbe essere usato per mandare email a indirizzi altrui. Si può aggiungere insieme al captcha.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Slug del modulo creato dal seed. */
const TONINATO_FORM_SLUG = 'modulo-contatti';

/**
 * ID del modulo da mostrare nella pagina Contatti: quello scelto nel campo "Modulo"
 * della pagina, altrimenti quello creato dal seed. 0 se CF7 non è attivo o il modulo non c'è.
 *
 * @param int $post_id Pagina Contatti.
 * @return int
 */
function toninato_contact_form_id( $post_id = 0 ) {
	if ( ! class_exists( 'WPCF7_ContactForm' ) ) {
		return 0;
	}
	$chosen = (int) toninato_field( 'form', 0, $post_id ? $post_id : false );
	if ( $chosen && 'wpcf7_contact_form' === get_post_type( $chosen ) ) {
		return $chosen;
	}
	$found = get_page_by_path( TONINATO_FORM_SLUG, OBJECT, 'wpcf7_contact_form' );
	return $found ? (int) $found->ID : 0;
}

/**
 * Tag speciale [_studio_email] = email di "Dati dell'attività".
 */
add_filter( 'wpcf7_special_mail_tags', function ( $output, $name ) {
	return '_studio_email' === $name ? toninato_info()['email'] : $output;
}, 10, 2 );

/**
 * Definizione del modulo contatti (usata da tools/seed-content.php per crearlo).
 * Campi come nel vecchio sito (nome, email, oggetto, messaggio) più il consenso privacy.
 *
 * @param string $sender Mittente delle email (quello predefinito di CF7 per il dominio del sito).
 * @return array { title, form, mail, messages }
 */
function toninato_contact_form_definition( $sender ) {
	$privacy = get_privacy_policy_url();
	$consent = $privacy
		? 'Ho letto l\'<a href="' . esc_url( $privacy ) . '" target="_blank" rel="noopener">informativa sulla privacy</a> e acconsento al trattamento dei miei dati per ricevere una risposta.'
		: 'Ho letto l\'informativa sulla privacy e acconsento al trattamento dei miei dati per ricevere una risposta.';

	$form = implode( "\n", array(
		'<div class="cf-row">',
		'<p class="cf-field"><label for="cf-nome">Nome *</label>[text* nome id:cf-nome autocomplete:name]</p>',
		'<p class="cf-field"><label for="cf-email">Email *</label>[email* email id:cf-email autocomplete:email]</p>',
		'</div>',
		'<p class="cf-field"><label for="cf-oggetto">Oggetto *</label>[text* oggetto id:cf-oggetto]</p>',
		'<p class="cf-field"><label for="cf-messaggio">Messaggio *</label>[textarea* messaggio id:cf-messaggio x6]</p>',
		'<div class="cf-check">[acceptance privacy] ' . $consent . ' [/acceptance]</div>',
		'<p class="cf-required">I campi contrassegnati da * sono obbligatori.</p>',
		'<p class="cf-submit">[submit class:btn class:btn--primary "Invia il messaggio"]</p>',
	) );

	return array(
		'title'    => 'Modulo contatti',
		'form'     => $form,
		'mail'     => array(
			'active'             => true,
			'subject'            => '[_site_title]: [oggetto]',
			'sender'             => $sender,
			'recipient'          => '[_studio_email]',
			'body'               => "Messaggio dal modulo contatti del sito\n\nNome: [nome]\nEmail: [email]\nOggetto: [oggetto]\n\n[messaggio]\n\n--\nInviato dal modulo contatti di [_site_url]",
			'additional_headers' => 'Reply-To: [email]',
			'attachments'        => '',
			'use_html'           => false,
			'exclude_blank'      => false,
		),
		'messages' => array(
			'mail_sent_ok'             => 'Grazie, il messaggio è stato inviato. Lo studio ti risponderà al più presto.',
			'mail_sent_ng'             => 'Non è stato possibile inviare il messaggio. Riprova più tardi o contatta lo studio per telefono.',
			'validation_error'         => 'Controlla i campi evidenziati e riprova.',
			'spam'                     => 'Non è stato possibile inviare il messaggio. Riprova più tardi o contatta lo studio per telefono.',
			'accept_terms'             => 'Per inviare il messaggio è necessario acconsentire al trattamento dei dati.',
			'invalid_required'         => 'Compila questo campo.',
			'invalid_too_long'         => 'Il testo è troppo lungo.',
			'invalid_too_short'        => 'Il testo è troppo corto.',
			'upload_failed'            => 'Caricamento non riuscito.',
			'invalid_email'            => 'Inserisci un indirizzo email valido.',
		),
	);
}
