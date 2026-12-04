import { TestBed } from '@angular/core/testing';
import { App } from './app';

describe('App', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({ imports: [App] }).compileComponents();
  });

  it('shows the recipe form and generation action', async () => {
    const fixture = TestBed.createComponent(App);
    await fixture.whenStable();
    const page = fixture.nativeElement as HTMLElement;
    expect(page.querySelector('h1')?.textContent).toContain('Turn your recipe into');
    expect(page.querySelector('#recipe-name')).toBeTruthy();
    expect(page.querySelector('#ingredients')).toBeTruthy();
    expect(page.querySelector('.generate-button')?.textContent).toContain('Generate recipe image');
  });

  it('sends the image request directly to the Python API', async () => {
    const app = TestBed.createComponent(App).componentInstance;
    app.useSuggestion(app.suggestions[0]);
    const image = 'data:image/png;base64,example';
    const fetchImage = vi.spyOn(globalThis, 'fetch').mockResolvedValue(Response.json({ image }));

    try {
      await app.generate();

      expect(fetchImage).toHaveBeenCalledWith('http://127.0.0.1:8000/api/generate-image', expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ recipeName: app.recipeName, ingredients: app.ingredients }),
      }));
      expect(app.image()).toBe(image);
      expect(app.generating()).toBe(false);
    } finally {
      fetchImage.mockRestore();
    }
  });
});
