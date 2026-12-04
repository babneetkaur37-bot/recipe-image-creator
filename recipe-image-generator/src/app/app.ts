import { Component, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-root',
  imports: [FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App {
  recipeName = '';
  ingredients = '';
  readonly generating = signal(false);
  readonly image = signal<string | null>(null);
  readonly error = signal('');
  readonly generatedName = signal('');

  readonly suggestions = [
    { name: 'Creamy tomato pasta', ingredients: 'Tomatoes, garlic, basil, cream, parmesan, pasta' },
    { name: 'Berry breakfast bowl', ingredients: 'Greek yogurt, blueberries, strawberries, granola, honey' },
    { name: 'Garden grain bowl', ingredients: 'Quinoa, avocado, cucumber, chickpeas, spinach, lemon' },
  ];

  useSuggestion(suggestion: { name: string; ingredients: string }): void {
    this.recipeName = suggestion.name;
    this.ingredients = suggestion.ingredients;
    this.error.set('');
  }

  async generate(): Promise<void> {
    if (this.generating()) return;
    if (!this.recipeName.trim() || !this.ingredients.trim()) {
      this.error.set('Please add both a recipe name and ingredients.');
      return;
    }

    this.generating.set(true);
    this.error.set('');
    this.image.set(null);
    try {
      const response = await fetch('http://127.0.0.1:8000/api/generate-image', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ recipeName: this.recipeName.trim(), ingredients: this.ingredients.trim() }),
      }).catch(() => {
        throw new Error('Could not reach the Python API. Start FastAPI on port 8000 and try again.');
      });
      const result: { image?: string; error?: string } | null = await response.json().catch(() => null);
      if (!response.ok) {
        throw new Error(result?.error || `The image generation server returned HTTP ${response.status}. Please try again.`);
      }
      if (!result?.image) throw new Error('No image was returned.');
      this.image.set(result.image);
      this.generatedName.set(this.recipeName.trim());
    } catch (error) {
      this.error.set(error instanceof Error ? error.message : 'Something went wrong. Please try again.');
    } finally {
      this.generating.set(false);
    }
  }

  download(): void {
    const image = this.image();
    if (!image) return;
    const link = document.createElement('a');
    link.href = image;
    link.download = `${this.generatedName().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'recipe'}-image.${image.startsWith('data:image/jpeg') ? 'jpg' : image.startsWith('data:image/webp') ? 'webp' : 'png'}`;
    link.click();
  }
}
