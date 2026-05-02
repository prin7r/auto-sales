<?php
/**
 * pSEO Custom Post Type — Register in WordPress
 * Add this to your theme's functions.php or as a must-use plugin
 * File: wp-content/mu-plugins/pseo-post-type.php
 */

add_action('init', function () {
    register_post_type('pseo_page', [
        'labels' => [
            'name'               => 'pSEO Pages',
            'singular_name'      => 'pSEO Page',
            'add_new'            => 'Add New pSEO Page',
            'add_new_item'       => 'Add New pSEO Page',
            'edit_item'          => 'Edit pSEO Page',
            'new_item'           => 'New pSEO Page',
            'view_item'          => 'View pSEO Page',
            'search_items'       => 'Search pSEO Pages',
            'not_found'          => 'No pSEO pages found',
            'not_found_in_trash' => 'No pSEO pages found in Trash',
        ],
        'public'              => true,
        'publicly_queryable'  => true,
        'show_ui'             => true,
        'show_in_menu'        => true,
        'show_in_rest'        => true,  // Required for WP REST API access
        'query_var'           => true,
        'rewrite'             => ['slug' => 'analytics', 'with_front' => false],
        'capability_type'     => 'post',
        'has_archive'         => true,
        'hierarchical'        => false,
        'menu_position'       => 20,
        'menu_icon'           => 'dashicons-chart-bar',
        'supports'            => ['title', 'editor', 'excerpt', 'thumbnail', 'custom-fields', 'revisions'],
        'template'            => [],
    ]);

    // Taxonomy for grouping pSEO pages by topic
    register_taxonomy('pseo_topic', 'pseo_page', [
        'labels' => [
            'name'              => 'pSEO Topics',
            'singular_name'     => 'pSEO Topic',
            'search_items'      => 'Search Topics',
            'all_items'         => 'All Topics',
            'edit_item'         => 'Edit Topic',
            'update_item'       => 'Update Topic',
            'add_new_item'      => 'Add New Topic',
            'new_item_name'     => 'New Topic Name',
            'menu_name'         => 'Topics',
        ],
        'hierarchical'      => true,
        'show_ui'           => true,
        'show_in_rest'      => true,
        'show_admin_column' => true,
        'query_var'         => true,
        'rewrite'           => ['slug' => 'analytics-topic'],
    ]);
});

// Flush rewrite rules on activation (run once)
register_activation_hook(__FILE__, function () {
    flush_rewrite_rules();
});

// Add Schema JSON-LD to pSEO pages from post meta
add_action('wp_head', function () {
    if (!is_singular('pseo_page')) return;
    $schema = get_post_meta(get_the_ID(), '_schema_json_ld', true);
    if ($schema) {
        echo '<script type="application/ld+json">' . $schema . '</script>' . PHP_EOL;
    }
});

// Add IndexNow key file endpoint (optional — alternative to file upload)
add_action('init', function () {
    $key = defined('INDEXNOW_KEY') ? INDEXNOW_KEY : get_option('indexnow_key', '');
    if ($key) {
        add_rewrite_rule('^' . $key . '\.txt$', 'index.php?indexnow_key=1', 'top');
    }
});
add_filter('query_vars', function ($vars) {
    $vars[] = 'indexnow_key';
    return $vars;
});
add_action('template_redirect', function () {
    if (get_query_var('indexnow_key')) {
        $key = defined('INDEXNOW_KEY') ? INDEXNOW_KEY : get_option('indexnow_key', '');
        header('Content-Type: text/plain');
        echo $key;
        exit;
    }
});
