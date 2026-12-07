// Rebuild (from the repo root): npx tailwindcss@3.4.17 -c tools/tailwind-storymap.config.js -i tools/tailwind-in.css -o vendor/tailwind-storymap.css --minify
module.exports = Object.assign({
      theme: {
        extend: {
          colors: {
            parchment: '#f8f5ee',
            parchmentDark: '#F2EEE6',
            ink: '#2a1a2c',
            inkMuted: '#4a4250',
            hairline: '#e4dccf',
            vandersample: '#C08A2E',
            tresample: '#3E7B5A',
            mustermann: '#4A6FA5',
            lefaux: '#9C4A6B',
            gold: '#C59B43',
          },
          fontFamily: {
            serif: ['"Playfair Display"', 'Georgia', 'serif'],
            sans: ['Inter', 'system-ui', 'sans-serif'],
          },
        },
      },
    }, {content: ['storymap.html', 'pictures.js', 'brand.js']});
