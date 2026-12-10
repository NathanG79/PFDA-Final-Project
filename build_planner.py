import csv
import pygame
import random
from math import tan, pi



class Upgrade():

    def __init__(self, mod_id=0, name="special\\The_Void", size=(54,63),
                 center_pos=(0,0), is_active=False, text=""):
        self.mod_id = mod_id
        self.name = name
        self.size = size
        self.center_pos = center_pos
        self.orig_pos = (center_pos[0] - self.size[0] / 2,
                         center_pos[1] - self.size[1] / 2)
        self.pos = self.orig_pos
        self.font = pygame.font.SysFont("segoe-ui-symbol", 15)
        self.name_font = pygame.font.SysFont("segoe-ui-symbol", 25)
        self.name_font.set_underline(True)
        self.colors = {
            "trans black": pygame.Color(0,0,0,200),
            "white": pygame.Color(255,255,255),
            "blue": pygame.Color(109,158,235),
            "red": pygame.Color(224,102,102),
            "grey": pygame.Color(50,50,50)
        }
        self._init_text(text)
        self.images = self._init_images()
        self.popup = self._init_popup_surface()
        self.is_active = is_active
        self.hover_id = None
        self.mutually_exclusives = []
        self.parents = []
        self.children = []
        self.last_alphas = [0,0,0,0,0]
        self.target_alphas = [255,0,0,0,0]
        self.current_alphas = [125,0,0,0,0]
        self.fade_length = 500
        self.fade_progress = 0
        self._update_alphas()
        self.active_highlight = None
        self.popup_offset = (50, -50)
        self.popup_pos = self._init_popup_pos()

    def _init_text(self, text):
        full_text = list_from_csv_item(text.replace("`",","))
        # I had replaced all , in mod descriptions with ` to avoid
        # issues with the csv format. So now have to swap them back.
        final_text = []
        max = 50
        for line in full_text:
            if line == "":
                final_text.append((False, (0,0,0), line))
            else:
                if line[0] == ">":
                    has_dot = True
                else:
                    has_dot = False
                new_line = line[2:]
                color = self._get_color(line[1])
                while len(new_line) > max:
                    split_id = new_line.find(" ", max)
                    if split_id != -1:
                        final_text.append((has_dot, color, new_line[0:split_id]))
                        new_line = new_line[split_id:]
                        new_line = new_line.lstrip()
                    else:
                        break
                    has_dot = False
                final_text.append((has_dot, color, new_line))
        self.text = final_text

    def _get_color(self, marker):
        match marker:
            case "+":
                return self.colors["blue"]
            case "=":
                return self.colors["white"]
            case "-":
                return self.colors["red"]
            case _:
                return self.colors["grey"]

    def _init_images(self):
        images = [pygame.image.load(f"icons\\{self.name}.webp")]
        for color in ("White", "Red", "Green", "Blue"):
            new_img = pygame.image.load(f"icons\\Special\\Highlight_{color}.png")
            images.append(new_img)
        for n in range(len(images)):
            images[n] = pygame.transform.scale(images[n], self.size)
        return images

    def _init_popup_surface(self):
        size = self._get_popup_size()
        rect = pygame.Rect((0, 0), size)
        popup = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(popup, self.colors["trans black"], rect,
                         border_radius = 10)
        pygame.draw.rect(popup, self.colors["white"], rect,
                         width = 2, border_radius = 10)
        dot = self.font.render("◈", True, (255,255,255))
        name_size = self._init_upgrade_name_display(popup)
        for id, text in enumerate(self.text):
            if text[0]:
                popup.blit(dot, (8, id * 20 + name_size[1]))
            text_surface = self.font.render(text[2], True, text[1])
            popup.blit(text_surface, (25, id * 20 + name_size[1]))
        return popup

    def _get_popup_size(self):
        width, height = self.name_font.size(self.name)
        for line in self.text:
            x,y = self.font.size(line[2])
            height += y
            if x > width:
                width = x
        width += 50 # extra padding
        height += 10 # extra padding
        return (width, height)

    def _init_upgrade_name_display(self, surface):
        name_text = self.name.replace("_", " ")
        name_render = self.name_font.render(name_text, True, (255,255,255))
        name_size = self.name_font.size(self.name)
        name_x_location = ((surface.width - name_size[0]) / 2, 0)
        surface.blit(name_render, name_x_location)
        return name_size

    def _init_popup_pos(self):
        pos = (self.pos[0] + self.popup_offset[0],
               self.pos[1] + self.popup_offset[1])
        if self.popup.get_width() + self.pos[0] + self.size[0] > 1900:
            pos = (pos[0] - self.popup.get_width() - self.size[0],
                   pos[1])
        return pos

    def draw_icon(self, surface):
        for image in self.images:
            surface.blit(image, self.pos)

    def draw_popup(self, surface):
        surface.blit(self.popup, self.popup_pos)

    def scroll(self, scroll_pos):
        self.pos = (self.orig_pos[0],
                    self.orig_pos[1] + scroll_pos)
        self.popup_pos = (self.pos[0] + self.popup_offset[0],
                          self.pos[1] + self.popup_offset[1])

    def toggle_activity(self):
        self.is_active = not self.is_active
        self._update_alphas()

    def set_activity(self, new_state):
        self.is_active = new_state
        self._update_alphas()

    def set_hover_id(self, hover_id):
        self.hover_id = hover_id
        self._update_alphas()

    def _update_alphas(self):
        # called when alpha changes for whatever reason
        self._determine_alphas()
        self.last_alphas = self.current_alphas
        self.fade_progress = 0
        self._apply_alphas()

    def _determine_alphas(self):
        # called to determine new alpha
        if self.hover_id in self.mutually_exclusives:
            # mutually exclusive with hovered upgrade
            if self.is_active: # mutually exclusive and on
                self.target_alphas = [200,0,200,0,0]
            else: # mutually exclusive and off
                self.target_alphas = [100,0,100,0,0]

        elif self.hover_id in self.children:
            # child of hovered upgrade
            if self.is_active: # child and on
                self.target_alphas = [150,0,0,0,150]
            else: #child and off
                self.target_alphas = [75,0,0,0,75]

        elif self.hover_id in self.parents:
            # parent of hovered upgrade
            if self.is_active: # parent and on
                self.target_alphas = [150,0,0,150,0]
            else: # parent and off
                self.target_alphas = [75,0,0,75,0]

        else:
            # not related to hovered upgrade
            match self.is_active, self.hover_id:
                case True, None: # on, nothing hovered
                    self.target_alphas = [255,255,0,0,0]
                case True, self.mod_id: # on, self hovered
                    self.target_alphas = [255,255,0,0,0]
                case True, _: # on, other hovered
                    self.target_alphas = [150,150,0,0,0]
                case False, None: # off, nothing hovered
                    self.target_alphas = [50,0,0,0,0]
                case False, self.mod_id: # off, self hovered
                    self.target_alphas = [255,0,0,0,0]
                case False, _: # off, other hovered
                    self.target_alphas = [25,0,0,0,0]

    def alpha_fade(self, dt):
        # called every frame to process current alpha state
        self.fade_progress += dt
        if self.fade_progress > self.fade_length:
            self.fade_progress = self.fade_length
        progress = (self.fade_progress / self.fade_length)
        for index in range(len(self.current_alphas)):
            target = self.target_alphas[index]
            last = self.last_alphas[index]
            new_alpha = (target - last) * progress + last
            self.current_alphas[index] = new_alpha
        self._apply_alphas()

    def _apply_alphas(self):
        for index, image in enumerate(self.images):
            image.set_alpha(self.current_alphas[index])

    def return_rect(self):
        rect = self.images[0].get_rect()
        rect = pygame.Rect(self.pos[0], self.pos[1],
                           rect[2], rect[3])
        return rect

    def set_relationships(self, relationships):
        self.mutually_exclusives = relationships[0]
        self.parents = relationships[1]
        self.children = relationships[2]


class AllUpgrades():

    def __init__(self):
        size_mult = 1/5
        self.size = (270 * size_mult, 315 * size_mult) # (54, 63)
        self._init_hex_collision_requirements()
        self.hover_id = None
        self.hover_time = 0
        self.popup_threshold = 500
        self.mods = []
        self.relationships = []
        self.categories = []
        self.id_dict = {}
        self.gear_count = 0
        with open('mods.csv') as file:
            csv_reader = csv.reader(file)
            next(csv_reader, None) # skip header
            for (mod_id, name, category, category_num, subcategory,
                 subcategory_num, group_num, num_in_group,
                 exclusive, parent, child, text) in csv_reader:
                mod_id = int(mod_id)
                x,y = self._get_position(category, int(subcategory_num),
                                         int(group_num), int(num_in_group))
                is_active = category == "gear" and int(num_in_group) == 0
                upgrade_object = Upgrade(mod_id, name, self.size, (x, y),
                                         is_active, text)
                rect = upgrade_object.return_rect()
                mutually_exclusive = list_from_csv_item(exclusive)
                parents = list_from_csv_item(parent)
                children = list_from_csv_item(child)
                self.mods.append([name, upgrade_object, rect])
                self.relationships.append([mutually_exclusive,
                                           parents, children])
                self.categories.append([category, int(category_num),
                                        subcategory, int(subcategory_num)])
                self.id_dict[name] = mod_id
                if category == "gear":
                    self.gear_count += 1
        # Has to be done after the fact, when
        # the ids of all upgrades are known
        self._convert_name_lists_to_id_lists()
        for n, relationships in enumerate(self.relationships):
            self.mods[n][1].set_relationships(relationships)

    def _init_hex_collision_requirements(self):
        # The math here is largely incomprehensible because I worked
        # everything out on Desmos, then simplified my solution as much
        # as possible before implementing it here.
        t = tan(pi / 6)
        w = self.size[0] / 2 * t
        h = self.size[1] / 2
        self.x_mult = (h * t / w) - t
        self.hex_checks = [h + w, 3 * h - w,
                           h - w, w - h]

    def _get_position(self, category, subcategory_num,
                      group_num, num_in_group):
        x, y = 0, 0
        x_diffs = (30, 0, 60, 30)
        y_diffs = (0, 50, 50, 100)
        if category == "gear":
            x = subcategory_num * 75
            y = num_in_group * (63 + 10) + 75
        elif category == "mod":
            x = (350 + x_diffs[num_in_group - 1] + 180 * (group_num % 7)
                 + 90 * ((group_num // 7) % 2))
            y = 75 + y_diffs[num_in_group - 1] + 150 * (group_num // 7)
        elif category == "super":
            if subcategory_num == 1:
                x = (350 + (((num_in_group % 3)) // 2) * 30
                     + (num_in_group // 3) * 60)
                y = 725 + ((-1 * num_in_group) % 3) * 50
            else:
                x = 380 + num_in_group * 60
                y = 875
        elif category == "wild":
            x = (830 + (((num_in_group % 3)) // 2) * 30 + (num_in_group // 3)
                 * 60 + (group_num - 1) * 30 + [0,480,840][subcategory_num])
            y = 725 + ((-1 * num_in_group) % 3) * 50
        return x, y

    def _convert_name_lists_to_id_lists(self):
        for mod_id, mod_rels in enumerate(self.relationships):
            for rel_type_id in range(len(mod_rels)):
                int_list = []
                for name in mod_rels[rel_type_id]:
                    if name != '':
                        int_list.append(self.id_dict[name])
                self.relationships[mod_id][rel_type_id] = int_list

    def draw(self, surface):
        for mod in self.mods:
            mod[1].draw_icon(surface)
        if self.hover_time > self.popup_threshold:
            if self.hover_id != None:
                self.mods[self.hover_id][1].draw_popup(surface)

    def scroll(self, scroll_pos):
        for mod in self.mods:
            mod[1].scroll(scroll_pos)
            mod[2] = mod[1].return_rect()

    def click(self):
        collision_id = self._get_mouse_collide()
        if collision_id != None:
            self.mods[collision_id][1].toggle_activity()
            self._disable_exclusives(collision_id)

    def hover(self, dt):
        new_id = self._get_mouse_collide()
        if new_id == self.hover_id:
            self.hover_time += dt
        else:
            self.hover_time = 0
            for mod in self.mods:
                mod[1].set_hover_id(new_id)
            self.hover_id = new_id

    def update_alphas(self, dt):
        for mod in self.mods:
            mod[1].alpha_fade(dt)

    def _get_mouse_collide(self):
        for id, mod in enumerate(self.mods):
            rect = mod[2]
            mouse_pos = pygame.mouse.get_pos()
            does_rect_collide = rect.collidepoint(mouse_pos)
            if does_rect_collide:
                if self._does_hexagon_collide(mouse_pos, rect):
                    return id
        return None

    def _does_hexagon_collide(self, mouse_pos, rect):
        x = (mouse_pos[0] - rect[0]) * self.x_mult
        y = mouse_pos[1] - rect[1]
        if y - x > self.hex_checks[0]:
            return False
        if y + x > self.hex_checks[1]:
            return False
        if y + x < self.hex_checks[2]:
            return False
        if y - x < self.hex_checks[3]:
            return False
        return True
    
    def _disable_exclusives(self, id):
        exclusives_list = self.relationships[id][0]
        for exclusive in exclusives_list:
            self.mods[exclusive][1].set_activity(False)

    def _is_popup_active(self, id):
        if id == self.hover_id:
            if self.hover_time > self.popup_threshold:
                return True
        return False

    def export_code(self):
        code = self._get_gear_codes()
        code.extend(self._get_other_codes())
        code = int_list_to_text_code(code)
        return code

    def _get_gear_codes(self):
        code = [
            self.id_dict["Blaster"], 
            self.id_dict["Standard_Shield"], 
            self.id_dict["Standard_Body"]
            ]
        for num in range(self.gear_count):
            if self.mods[num][1].is_active:
                gear_type = self.categories[num][3] - 1
                code[gear_type] = num
        return code

    def _get_other_codes(self):
        code = []
        power = 0
        for index in range(self.gear_count, len(self.mods)):
            if power == 0:
                code.append(0)
            if self.mods[index][1].is_active:
                code[-1] += 2 ** power
            power += 1
            if power == 6:
                power = 0
        return code

    def import_code(self, code):
        gear_codes = code[:3]
        other_codes = self._break_list(code[3:])
        self._import_gear_codes(gear_codes)
        self._import_other_codes(other_codes)

    def _import_gear_codes(self, gear_codes):
        for mod_id, mod in enumerate(self.mods[:self.gear_count]):
            activity = mod_id in gear_codes
            mod[1].set_activity(activity)

    def _import_other_codes(self, other_codes):
        for index, num in enumerate(other_codes[:len(self.mods) - self.gear_count]):
            activity = num == 1
            self.mods[index + self.gear_count][1].set_activity(activity)

    def _break_list(self, list):
        # break list of ints ranging 0-63 into list of ints ranging 0-1
        new_list = []
        for num in list:
            section = []
            while num > 0:
                section.append(num % 2)
                num //= 2
            while len(section) < 6:
                section.append(0)
            new_list.extend(section)
        return(new_list)

    def disable_all(self):
        for mod in self.mods:
            mod[1].set_activity(False)

    def randomize(self):
        for mod in self.mods:
            mod[1].set_activity(False)
        count = 50
        mod_count = len(self.mods) - 1
        while count > 0:
            target = random.randint(0,mod_count)
            if self._check_if_can_be_activated(target):
                self.mods[target][1].set_activity(True)
                count -= 1

    def _check_if_can_be_activated(self, id):
        if self.mods[id][1].is_active:
            return False
        if self.relationships[id][0] != []:
            for exc in self.relationships[id][0]:
                if self.mods[exc][1].is_active:
                    return False
        if self.relationships[id][1] == []:
            return True
        else:
            for parent in self.relationships[id][1]:
                if not self.mods[parent][1].is_active:
                    return False
            return True


class TextInputBox():

    def __init__(self):
        self.orig_pos = (800, 900)
        self.pos = self.orig_pos
        self.size = (500, 50)
        self.color = pygame.Color(100,100,100)
        self.rect = pygame.Rect(self.pos, self.size)
        self.is_active = False
        self.text = ""
        self.font = pygame.font.SysFont("segoe-ui-symbol", 15)
        self.surface = pygame.Surface(self.size)
        self._update_surface()

    def _update_surface(self):
        self.surface.fill(self.color)
        text_surface = self.font.render(self.text, True, (255,255,255))
        self.surface.blit(text_surface, (15, 15))

    def draw(self, surface):
        surface.blit(self.surface, self.pos)

    def scroll(self, scroll_pos):
        self.pos = (self.orig_pos[0],
                    self.orig_pos[1] + scroll_pos)
        self.rect = pygame.Rect(self.pos, self.size)

    def click(self):
        mouse_pos = pygame.mouse.get_pos()
        does_collide = self.rect.collidepoint(mouse_pos)
        if does_collide:
            self.is_active = True
        else:
            self.is_active = False

    def take_key_input(self, key_input):
        if self.is_active:
            if key_input.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                self.text += key_input.unicode
        self._update_surface()

    def set_contents(self, contents):
        self.text = contents
        self._update_surface()


class Buttons():

    def __init__(self):
        self.orig_pos = (920, 975)
        self.size = (50, 50)
        self.gap = 20
        self.buttons = ("Export", "Import", "Disable", "Randomize")
        self.count = len(self.buttons)
        self.images = self._init_images()
        self.positions = self._update_positions(0)
        self.rects = self._update_rects()

    def _init_images(self):
        images = []
        for button in self.buttons:
            new_image = pygame.image.load(f"icons\\Special\\Button_{button}.png")
            new_image = pygame.transform.scale(new_image, self.size)
            images.append(new_image)
        return images

    def _update_positions(self, scroll_pos):
        total_offset = 0
        positions = []
        for n in range(self.count):
            new_pos = (self.orig_pos[0] + total_offset, self.orig_pos[1] + scroll_pos)
            positions.append(new_pos)
            total_offset += self.gap + self.size[1]
        return positions

    def _update_rects(self):
        rects = []
        for pos in self.positions:
            rects.append(pygame.Rect(pos, self.size))
        return rects

    def draw(self, surface):
        for n, image in enumerate(self.images):
            surface.blit(image, self.positions[n])

    def scroll(self, scroll_pos):
        self.positions = self._update_positions(scroll_pos)
        self.rects = self._update_rects()

    def click(self):
        mouse_pos = pygame.mouse.get_pos()
        for index, rect in enumerate(self.rects):
            if rect.collidepoint(mouse_pos):
                return self.buttons[index]
        return None




def limit_value_to_range(min, target, max):
    try:
        if target < min:
            return min
        elif target > max:
            return max
        else:
            return target
    except TypeError:
        if type(min) != type(target):
            problem = ["min", type(min)]
        elif type(max) != type(target):
            problem = ["max", type(max)]
        print(f"TypeError: limit_value function recieved",
              f"mismatched types {problem[0]} and target",
              f"parameters ({problem[1]} vs {type(target)})")
        return None


def list_from_csv_item(item):
    return item.split(";")


def int_list_to_text_code(list):
    """
    Converts a list of integers into a string.
    Both forms contain the state of all upgrades.

    :param list: List of integers representing the state of all upgrades.
    :type list: list of integers

    :returns: String represeting the state of all upgrades.
    :rtype: str
    """
    resulting_code = ""
    characters = ["0","1","2","3","4","5","6","7","8","9","a","b","c",
                  "d","e","f","g","h","i","j","k","l","m","n","o","p",
                  "q","r","s","t","u","v","w","x","y","z","A","B","C",
                  "D","E","F","G","H","I","J","K","L","M","N","O","P",
                  "Q","R","S","T","U","V","W","X","Y","Z","-","_"]
    for num in list:
        try:
            resulting_code += characters[num]
        except IndexError:
            print("ValueError: int_list_to_text_code function received", 
                  " list with integer element out of range.")
        except TypeError:
            print("TypeError: int_list_to_text_code function received",
                  " list containing non-integer element.")
    return resulting_code


def text_code_to_int_list(code):
    """
    Converts a list of integers into a string.
    Both forms contain the state of all upgrades.

    :param code: String represeting the state of all upgrades.
    :type code: str

    :returns: List of integers representing the state of all upgrades.
    :rtype: list of integers
    """
    resulting_list = []
    characters = ["0","1","2","3","4","5","6","7","8","9","a","b","c",
                  "d","e","f","g","h","i","j","k","l","m","n","o","p",
                  "q","r","s","t","u","v","w","x","y","z","A","B","C",
                  "D","E","F","G","H","I","J","K","L","M","N","O","P",
                  "Q","R","S","T","U","V","W","X","Y","Z","-","_"]
    try:
        for char in code:
            resulting_list.append(characters.index(char))
    except ValueError:
        print(f"ValueError: received code with invalid element: {char}")
    return resulting_list


def are_copy_or_paste_keys_pressed(key):
    """
    Checks if the recieved key is any of the
    keys required for copying or pasting

    :param key: integer returned from event.key
    :type key: int

    :returns: True or False
    :rtype: bool
    """
    acceptable_keys = [pygame.K_LCTRL, pygame.K_RCTRL, pygame.K_c, pygame.K_v]
    for acceptable_key in acceptable_keys:
        if acceptable_key == key:
            return True
    return False


def should_copy_or_paste():
    """
    Checks if ctrl+c or ctrl+v are being held down.
    Returns string containing which is held.

    :returns: "copy" if ctrl and c are held,
              "paste" if ctrl and v are held,
              otherwise ""
    :rtype: str
    """
    result = ""
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]:
        if keys[pygame.K_c]:
            result = "copy"
        elif keys[pygame.K_v]:
            result = "paste"
    return result




def main():
    pygame.init()
    allUpgrades = AllUpgrades()
    box = TextInputBox()
    buttons = Buttons()
    pygame.display.set_caption("Nova Drift Build Planner")
    resolution = pygame.display.list_modes()[0]
    screen = pygame.display.set_mode(resolution)

    clock = pygame.time.Clock()
    dt = 0
    bg_color = pygame.Color(50, 50, 50)

    running = True
    scroll_direction = 0
    scroll_pos = 0
    min_scroll = -1000
    max_scroll = 0
    copy_paste_status = ""
    while running:
        # Event Loop
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 4:
                    scroll_direction = 1
                elif event.button == 5:
                    scroll_direction = -1
            if event.type == pygame.KEYDOWN:
                box.take_key_input(event)

                if are_copy_or_paste_keys_pressed(event.key):
                    copy_paste_status = should_copy_or_paste()

        # Game logic
        if scroll_direction != 0:
            scroll_pos += dt * scroll_direction * 2
            scroll_pos = limit_value_to_range(min_scroll, scroll_pos,
                                              max_scroll)
            allUpgrades.scroll(scroll_pos)
            box.scroll(scroll_pos)
            buttons.scroll(scroll_pos)

        if copy_paste_status == "copy":
            text = box.text
            pygame.scrap.put_text(text)
        elif copy_paste_status == "paste":
            text = pygame.scrap.get_text()
            box.set_contents(text)

        if pygame.mouse.get_just_pressed()[0]:
            allUpgrades.click()
            box.click()
            match buttons.click():
                case "Export":
                    code = allUpgrades.export_code()
                    box.set_contents(code)
                case "Import":
                    in_code = text_code_to_int_list(box.text)
                    allUpgrades.import_code(in_code)
                case "Disable":
                    allUpgrades.disable_all()
                case "Randomize":
                    allUpgrades.randomize()

        allUpgrades.hover(dt)
        allUpgrades.update_alphas(dt)

        # Render & Display
        screen.fill(bg_color)
        box.draw(screen)
        buttons.draw(screen)
        allUpgrades.draw(screen)
        pygame.display.flip()
        dt = clock.tick(60)
        scroll_direction = 0
        copy_paste_status = ""

    pygame.quit()


if __name__ == "__main__":
    main()