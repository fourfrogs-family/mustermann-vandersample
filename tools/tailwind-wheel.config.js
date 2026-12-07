// Rebuild (from the repo root): npx tailwindcss@3.4.17 -c tools/tailwind-wheel.config.js -i tools/tailwind-in.css -o vendor/tailwind-wheel.css --minify
module.exports = Object.assign({
      theme: {
        extend: {
          colors: {
            parchment: '#f8f5ee',
            paper: '#FFFFFF',
            ink: '#2a1a2c',
            muted: '#4a4250',
            hairline: '#e4dccf',
            mustermann: '#4A6FA5',
            lefaux: '#9C4A6B',
            vandersample: '#C08A2E',
            tresample: '#3E7B5A',
          },
          fontFamily: {
            serif: ['"Playfair Display"', 'Georgia', 'serif'],
            sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
          }
        }
      }
    }, {content: ['wheel.html', 'pictures.js', 'brand.js']});
