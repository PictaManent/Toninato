<?php
/**
 * Template Name: Contatti
 *
 * Recapiti dello studio e contenuto della pagina.
 */

get_header();

$info      = toninato_info();
$c         = toninato_contatti_defaults();
$fissi     = toninato_phones( 'fisso' );
$cellulari = toninato_phones( 'cellulare' );
?>

<main id="main" class="site-main">
	<?php while ( have_posts() ) : the_post(); ?>

		<?php get_template_part( 'template-parts/page-hero', null, array( 'fallback' => 'targa-studio.jpg' ) ); ?>

		<section class="section page-body">
			<div class="container">
				<div class="contact-grid">
					<a class="contact-card" href="<?php echo esc_url( $info['maps'] ); ?>" target="_blank" rel="noopener">
						<span class="contact-card__icon"><?php echo toninato_icon( 'pin' ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
						<span class="contact-card__label"><?php echo esc_html( toninato_field( 'address_label', $c['address_label'] ) ); ?></span>
						<span class="contact-card__value"><?php echo esc_html( $info['address'] ); ?><br><?php echo esc_html( $info['cap'] . ' ' . $info['city'] . ' (' . $info['province'] . ')' ); ?></span>
						<span class="contact-card__more"><?php echo esc_html( toninato_field( 'address_action', $c['address_action'] ) ); ?></span>
					</a>
					<?php
					$phone_cards = array(
						array( 'list' => $fissi, 'icon' => 'phone', 'label' => toninato_field( 'phone_label', $c['phone_label'] ), 'action' => toninato_field( 'phone_action', $c['phone_action'] ) ),
						array( 'list' => $cellulari, 'icon' => 'mobile', 'label' => toninato_field( 'mobile_label', $c['mobile_label'] ), 'action' => toninato_field( 'mobile_action', $c['mobile_action'] ) ),
					);
					foreach ( $phone_cards as $card ) :
						if ( ! $card['list'] ) {
							continue;
						}
						$single = 1 === count( $card['list'] );
						?>
						<?php if ( $single ) : ?>
							<a class="contact-card" href="tel:<?php echo esc_attr( $card['list'][0]['tel'] ); ?>">
						<?php else : ?>
							<div class="contact-card">
						<?php endif; ?>
							<span class="contact-card__icon"><?php echo toninato_icon( $card['icon'] ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
							<span class="contact-card__label"><?php echo esc_html( $card['label'] ); ?></span>
							<?php if ( $single ) : ?>
								<span class="contact-card__value"><?php echo esc_html( $card['list'][0]['label'] ); ?></span>
							<?php else : ?>
								<span class="contact-card__value contact-card__value--list">
									<?php foreach ( $card['list'] as $phone ) : ?>
										<a href="tel:<?php echo esc_attr( $phone['tel'] ); ?>"><?php echo esc_html( $phone['label'] ); ?></a>
									<?php endforeach; ?>
								</span>
							<?php endif; ?>
							<span class="contact-card__more"><?php echo esc_html( $card['action'] ); ?></span>
						<?php echo $single ? '</a>' : '</div>'; ?>
					<?php endforeach; ?>
					<a class="contact-card" href="mailto:<?php echo esc_attr( antispambot( $info['email'] ) ); ?>">
						<span class="contact-card__icon"><?php echo toninato_icon( 'mail' ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
						<span class="contact-card__label"><?php echo esc_html( toninato_field( 'email_label', $c['email_label'] ) ); ?></span>
						<span class="contact-card__value"><?php echo esc_html( antispambot( $info['email'] ) ); ?></span>
						<span class="contact-card__more"><?php echo esc_html( toninato_field( 'email_action', $c['email_action'] ) ); ?></span>
					</a>
				</div>

				<?php if ( get_the_content() ) : ?>
					<div class="entry-content entry-content--center contact-text">
						<?php the_content(); ?>
					</div>
				<?php endif; ?>
			</div>
		</section>

		<?php
		$form_id  = toninato_contact_form_id( get_the_ID() );
		$address  = $info['address'] . ', ' . $info['cap'] . ' ' . $info['city'] . ' ' . $info['province'];
		$map_src  = 'https://www.google.com/maps?q=' . rawurlencode( $address ) . '&output=embed';
		?>
		<section class="section contact-more">
			<div class="container contact-more__grid<?php echo $form_id ? '' : ' contact-more__grid--single'; ?>">

				<?php if ( $form_id ) : ?>
					<div class="contact-form" id="modulo">
						<p class="overline"><?php echo esc_html( toninato_field( 'form_overline', $c['form_overline'] ) ); ?></p>
						<h2 class="contact-form__title"><?php echo esc_html( toninato_field( 'form_title', $c['form_title'] ) ); ?></h2>
						<?php $form_text = toninato_field( 'form_text', $c['form_text'] ); ?>
						<?php if ( $form_text ) : ?>
							<p class="contact-form__text"><?php echo esc_html( $form_text ); ?></p>
						<?php endif; ?>
						<?php echo do_shortcode( '[contact-form-7 id="' . (int) $form_id . '" html_class="cf"]' ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
					</div>
				<?php endif; ?>

				<div class="contact-map">
					<h2 class="contact-map__title"><?php echo esc_html( toninato_field( 'map_title', $c['map_title'] ) ); ?></h2>
					<div class="contact-map__frame" data-map-src="<?php echo esc_url( $map_src ); ?>" data-map-title="<?php echo esc_attr( 'Mappa: ' . $address ); ?>">
						<div class="contact-map__placeholder">
							<span class="contact-map__pin"><?php echo toninato_icon( 'pin' ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
							<p class="contact-map__address">
								<?php echo esc_html( $info['address'] ); ?><br>
								<?php echo esc_html( $info['cap'] . ' ' . $info['city'] . ' (' . $info['province'] . ')' ); ?>
							</p>
							<button type="button" class="btn btn--primary contact-map__button"><?php echo esc_html( toninato_field( 'map_button', $c['map_button'] ) ); ?></button>
							<?php $map_note = toninato_field( 'map_note', $c['map_note'] ); ?>
							<?php if ( $map_note ) : ?>
								<p class="contact-map__note"><?php echo esc_html( $map_note ); ?></p>
							<?php endif; ?>
						</div>
					</div>
					<a class="link-more" href="<?php echo esc_url( $info['maps'] ); ?>" target="_blank" rel="noopener">
						<?php echo esc_html( toninato_field( 'address_action', $c['address_action'] ) ); ?> <?php echo toninato_icon( 'arrow' ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
					</a>
				</div>

			</div>
		</section>

	<?php endwhile; ?>
</main>

<?php
get_footer();
